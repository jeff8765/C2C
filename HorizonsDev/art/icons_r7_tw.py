"""Horizons round 7 "Tapestry", batch TW - the thread "the Word" (signals, books, press, networks).

Nine technology emblems (fin(cv, 'azure')), eleven ordinary buildings (bronze before the Industrial era, steel after,
the space relay 'violet') and six wonders drawn as icon + splash from ONE scene function (World Wonders gold, the
capstone Stationers' Hall silver). Where a wonder's splash brief asks for a different view than its icon (an
interior, a crowd), the function branches on ICON: the icon is the emblem, the splash the full painting.

Render:   python icons_r7_tw.py [ids]                 (icons)
          PAINT_MODE=splash python icons_r7_tw.py ids  (wonder splashes)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, bez, blade
from icons_r4_qa import body, hd, spoly, sline, ellp, arcpts, rp, sitting
from icons_r6_outbound import starfield, bowl
from icons_r2_ev import vmask

ICON = (MODE == 'icon')


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def h01(i):
    """Deterministic hash 0..1 (scalar or array)."""
    v = np.sin(np.asarray(i, np.float64) * 12.9898 + 78.233) * 43758.5453
    return v - np.floor(v)


def grain_field(cv, col, scale=60.0, vertical=False, k=0.25, warp=6.0, nscale=3):
    """Wood colour field with grain stripes."""
    n = noise(cv.rng, nscale, 3)
    u = XN if vertical else YN
    s = (0.5 + 0.5 * np.sin(u * scale + n * warp)) ** 3
    return np.clip(full3(col) * (1 + k * 0.4 - k * s)[..., None], 0, 1)


def tex(cv, col, scale=20, k=0.2, oct=3):
    n = noise(cv.rng, scale, oct)
    return np.clip(full3(col) * (1 - k / 2 + k * n)[..., None], 0, 1)


def T(cx, cy, ang):
    """Local (u, v) -> screen, rotated ang degrees counter-clockwise about (cx, cy)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (cx + u * ca + v * sa, cy - u * sa + v * ca)


def man(cv, x, base, s, d, cloth, skin='#d8a07a', legc='#3a3a44', shoe='#2a1e18', arms=None, legs=None, robe=None,
        robec=None, hr=None, sleeve=0.9, sh=0.3, **hk):
    """Standing person built from qa's body() + hd(). Points are (u, v): u forward (times d), v up from the feet,
    both in units of s. Returns (body dict, head centre, head radius)."""
    P = lambda u, v: (x + d * u * s, base - v * s)
    hip, neck, head = P(0.0, 0.44), P(0.0, 0.76), P(0.015, 0.865)
    if legs is None:
        legs = ([(-0.03, 0.22), (-0.05, 0.0)], [(0.03, 0.22), (0.05, 0.0)])
    L = tuple(None if l is None else [P(*q) for q in l] for l in legs)
    if arms is None:
        arms = ([(-0.03, 0.58), (-0.02, 0.43)], [(0.03, 0.58), (0.04, 0.43)])
    A = tuple(None if a is None else [P(*q) for q in a] for a in arms)
    rb = [P(*q) for q in robe] if robe else None
    b = body(cv, neck, hip, s, d, arms=A, legs=L, cloth=cloth, skin=skin, legc=legc, shoe=shoe, sleeve=sleeve, robe=rb,
             robec=robec, head=head, sh=sh)
    r = hr or s * 0.09
    hd(cv, head[0], head[1], r, skin, d=d, **hk)
    return b, head, r


def mech(cv, cx, cy, L, la, ra, reg=0.0, col='#1d1915', th=None, hub='#8a8278', slats=True):
    """Chappe semaphore head: regulator beam of length L centred on (cx, cy), rotated reg degrees (CCW); an indicator
    arm of length 0.32 L at each end, at screen angles la / ra (degrees CCW from +x), each with a counterweight rod."""
    th = th or L * 0.06
    P = T(cx, cy, reg)
    ends = [P(-L / 2, 0), P(L / 2, 0)]
    regm = poly([P(-L / 2, -th / 2), P(L / 2, -th / 2), P(L / 2, th / 2), P(-L / 2, th / 2)])
    armsm, rods = Z(), Z()
    aw = th * 1.15
    for (ex, ey), a in zip(ends, (la, ra)):
        Q = T(ex, ey, a)
        armsm = union(armsm, poly([Q(0, -aw / 2), Q(L * 0.32, -aw * 0.42), Q(L * 0.32, aw * 0.42), Q(0, aw / 2)]))
        rods = union(rods, line([Q(0, 0), Q(-L * 0.12, 0)], max(th * 0.3, mw(0.008, 0.002))))
        rods = union(rods, ell(*Q(-L * 0.12, 0), th * 0.45))
    cv.shape(rods, darken(col, 0.0), bevel=0.003, shadow=0.15, outline=0.4, ow=mw(0.006, 0.003))
    cv.shape(regm, col, bevel=max(0.003, th * 0.3), gloss=0.35, shadow=0.25, outline=0.5, ow=mw(0.008, 0.003))
    cv.shape(armsm, col, bevel=max(0.003, th * 0.3), gloss=0.35, shadow=0.25, outline=0.5, ow=mw(0.008, 0.003))
    if slats and L > 0.25:
        sl = Z()
        for (ex, ey), a in zip(ends, (la, ra)):
            Q = T(ex, ey, a)
            for k in range(1, 6):
                u = L * 0.32 * k / 6.0
                sl = union(sl, line([Q(u, -aw * 0.4), Q(u, aw * 0.4)], max(0.002, th * 0.12), round_caps=False))
        cv.add('#8a8a90', sl * armsm * 0.35)
    for (ex, ey) in ends + [(cx, cy)]:
        cv.shape(ell(ex, ey, th * 0.42), hub, bevel=0.003, gloss=0.6, shadow=0, outline=0.4, ow=mw(0.005, 0.002))


def stone_house(cv, cx, base, s, hz=0.0, hazec='#cfe0ee', col='#bdb4a4', roof='#5c5652', mast='#3a2e24', sh=0.3,
                wf=0.40, hf=0.30):
    """Chappe station: a small square stone house with a pitched roof and the mast rising from its ridge.
    s = height from the ground to the mast top. Returns the mast-top point."""
    M = lambda c: mix(c, hazec, hz)
    w, h = s * wf, s * hf
    top = base - s
    ol = 0.5 * (1 - 0.6 * hz)
    mw_ = max(s * 0.022, mw(0.012, 0.003))
    cv.shape(rect(cx - mw_ / 2, top, cx + mw_ / 2, base - h), M(mast), bevel=0.003, gloss=0.2, shadow=sh * (1 - hz),
             outline=ol, ow=mw(0.006, 0.003))
    cv.shape(rect(cx - w / 2, base - h, cx + w / 2, base + 0.004), M(col), bevel=max(0.003, s * 0.02), gloss=0.15,
             shadow=sh * (1 - hz), outline=ol, ow=mw(0.007, 0.003))
    cv.shape(poly([(cx - w * 0.6, base - h + 0.003), (cx, base - h - s * 0.12), (cx + w * 0.6, base - h + 0.003)]),
             M(roof), bevel=max(0.003, s * 0.02), gloss=0.2, shadow=0.2 * (1 - hz), outline=ol, ow=mw(0.007, 0.003))
    if s > 0.08:
        cv.over(M('#2a221e'), rect(cx - w * 0.12, base - h * 0.62, cx + w * 0.12, base) * 0.9)
        cv.over(M('#2a2a34'), rect(cx + w * 0.22, base - h * 0.75, cx + w * 0.38, base - h * 0.45) * 0.85)
        cv.over(M('#2a2a34'), rect(cx - w * 0.38, base - h * 0.75, cx - w * 0.22, base - h * 0.45) * 0.85)
    return (cx, top)


def mound(cx, crest, rx, ry):
    """A hill: the top of a wide ellipse plus everything under it."""
    return union(ell(cx, crest + ry, rx, ry, soft=1.0), rect(cx - rx, crest + ry, cx + rx, 1.2) * 0)


def hill_layer(cv, pts, col, hz=0.0, hazec='#cfe0ee', y1=1.2, soft=1.0):
    """Smooth hill silhouette through (x, y) crest points, filled down to the bottom."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    xx = np.linspace(XMIN - 0.1, XMAX + 0.1, 400)
    prof = np.interp(xx, xs, ys)
    ptsx = list(zip(xx, prof)) + [(XMAX + 0.1, y1), (XMIN - 0.1, y1)]
    m = poly(ptsx, soft=soft)
    c = mix(col, hazec, hz)
    g = vgrad(lighten(c, 0.08), darken(c, 0.25), min(ys), max(ys) + 0.25)
    gn = noise(cv.rng, 18, 3)
    cv.over(np.clip(g * (0.93 + 0.14 * gn[..., None]), 0, 1), m)
    cv.mul(np.clip(m - shift(m, 0, 0.006), 0, 1), 0.0)
    return m


def tablet_marks(cx, cy, s, ang=0.0):
    """Proto-cuneiform tablet face: three pictographs and rows of round number impressions (masks: signs, holes)."""
    P = T(cx, cy, ang)
    w = s * 0.022
    sg = Z()
    # an ear of barley
    sg = union(sg, line([P(-s * 0.30, -s * 0.30), P(-s * 0.30, s * 0.02)], w))
    for k in range(4):
        v = -s * 0.26 + k * s * 0.07
        sg = union(sg, line([P(-s * 0.30, v + s * 0.035), P(-s * 0.37, v)], w), line([P(-s * 0.30, v + s * 0.035), P(-s * 0.23, v)], w))
    # a jar
    jar = [P(-s * 0.035, -s * 0.30), P(-s * 0.035, -s * 0.26), P(-s * 0.10, -s * 0.22), P(-s * 0.125, -s * 0.15),
           P(-s * 0.09, -s * 0.07), P(0.0, -s * 0.03), P(s * 0.09, -s * 0.07), P(s * 0.125, -s * 0.15), P(s * 0.10, -s * 0.22),
           P(s * 0.035, -s * 0.26), P(s * 0.035, -s * 0.30), P(-s * 0.035, -s * 0.30)]
    sg = union(sg, line(jar, w), line([P(-s * 0.08, -s * 0.17), P(s * 0.08, -s * 0.17)], w * 0.8))
    # a bowl
    sg = union(sg, line([P(s * 0.18, -s * 0.22), P(s * 0.22, -s * 0.10), P(s * 0.30, -s * 0.07), P(s * 0.38, -s * 0.10), P(s * 0.42, -s * 0.22),
                         P(s * 0.18, -s * 0.22)], w))
    # dividing line
    sg = union(sg, line([P(-s * 0.42, s * 0.08), P(s * 0.42, s * 0.08)], w * 0.8))
    holes = Z()
    for k in range(5):
        holes = union(holes, ell(*P(-s * 0.34 + k * s * 0.085, s * 0.19), s * 0.034))
    for k in range(3):
        holes = union(holes, ellp(*P(s * 0.12 + k * s * 0.1, s * 0.19), s * 0.05, s * 0.025, -ang))
    for k in range(4):
        holes = union(holes, ell(*P(-s * 0.34 + k * s * 0.085, s * 0.31), s * 0.026))
    return sg, holes


def cone_column(cv, x0, x1, y0, y1, rng, cols=('#c8402e', '#1e1a18', '#efe6d4'), cap='#b07a50'):
    """Column faced with a mosaic of coloured clay cones (Uruk): zigzag and lozenge bands."""
    m = rect(x0, y0, x1, y1)
    cx, w = (x0 + x1) / 2, (x1 - x0) / 2
    u = np.clip((XN - cx) / w, -1, 1)
    # cylinder: compress the pattern toward the edges
    ang = np.arcsin(u)
    cell = 0.03
    a_ = ang / cell * w * 1.4
    yy = (YN - y0) / cell
    zig = np.abs(((a_ + yy * 0.0) % 4.0) - 2.0)
    band_ = np.floor((yy + zig) / 2.0) % 3
    col = np.zeros((H, W, 3), np.float32)
    for i, c in enumerate(cols):
        col += (band_ == i)[..., None] * C(c)
    dots = (np.sin(a_ * math.pi * 2) * np.sin(yy * math.pi * 2)) > 0.2
    col = col * (0.8 + 0.2 * dots[..., None])
    cv.shape(m, col, bevel=w * 0.9, depth=1.2, gloss=0.2, shadow=0.35, grad=0)
    cv.shape(rect(x0 - w * 0.25, y1 - 0.02, x1 + w * 0.25, y1 + 0.01), cap, bevel=0.006, shadow=0.2)
    cv.shape(rect(x0 - w * 0.25, y0 - 0.012, x1 + w * 0.25, y0 + 0.02), cap, bevel=0.006, shadow=0.2)


def codices(cv, x0, x1, y0, y1, shelves, rng, wood='#5a3a22'):
    """A bookcase of bound codices: frame, shelves, leather spines with raised bands."""
    cv.shape(rect(x0, y0, x1, y1), darken(wood, 0.25), bevel=0.01, gloss=0.1, shadow=0.35)
    cv.over('#1a120c', rect(x0 + 0.015, y0 + 0.015, x1 - 0.015, y1 - 0.015) * 0.9)
    hs = (y1 - y0 - 0.03) / shelves
    pal = ['#7a3a22', '#5a2a1a', '#8a5a2a', '#3a2a1e', '#6a4a2a', '#9a6a3a', '#4a3a2a', '#7a2a24']
    groups = {c: [] for c in pal}
    bands_ = []
    boards = []
    for sI in range(shelves):
        sb = y0 + 0.015 + hs * (sI + 1)
        x = x0 + 0.02
        flip = sI % 2
        while x < x1 - 0.03:
            bw = 0.018 + 0.016 * rng.random()
            bh = hs * (0.62 + 0.3 * rng.random())
            c = pal[int(rng.integers(0, len(pal)))]
            # alternate books into two passes so that neighbours keep their own outline
            groups[c].append((x, sb - 0.012 - bh, x + bw, sb - 0.012))
            for k in (0.2, 0.45, 0.7):
                bands_.append((x + 0.002, sb - 0.012 - bh * (1 - k), x + bw - 0.002, sb - 0.012 - bh * (1 - k) + 0.004))
            x += bw + 0.002
            if rng.random() < 0.08:
                x += 0.02
        boards.append((x0 + 0.01, sb - 0.014, x1 - 0.01, sb + 0.004))
    for c, rs in groups.items():
        if rs:
            cv.shape(rects(rs), c, bevel=0.005, gloss=0.25, shadow=0.25, outline=0.4, ow=0.003)
    cv.add('#e8c890', rects(bands_) * 0.22)
    cv.shape(rects(boards), wood, bevel=0.004, gloss=0.2, shadow=0.3)


# ============================================================== technologies (azure emblems)
def hz_tech_signaling():
    cv = Canvas(70101)
    cv.fill(vgrad('#5a70a6', '#f6d0a0', 0.0, 0.84))
    cv.add('#ffcf8a', ell(0.5, 0.9, 0.7, 0.25, soft=30) * 0.35)
    hill_layer(cv, [(XMIN - 0.1, 0.80), (0.2, 0.78), (0.6, 0.81), (XMAX + 0.1, 0.79)], '#4a3c48')
    # the column of smoke, drifting up and to the right
    sm = Z()
    for i in range(14):
        t = i / 13.0
        x = 0.49 + 0.16 * t ** 1.3 + 0.03 * math.sin(t * 7.0) + (0.03 if i % 2 else -0.02) * t
        y = 0.46 - 0.44 * t
        r = 0.08 + 0.09 * t
        sm = union(sm, ell(x, y, r, r * 0.85, soft=2.0))
    cv.shape(sm, vgrad('#7a7a84', '#4a4a52', 0.0, 0.45), bevel=0.06, depth=1.2, gloss=0.08, shadow=0.2, outline=0.35, grad=0)
    cv.mul(sm * np.clip((noise(cv.rng, 14, 2) - 0.5) * 2.5, 0, 1), 0.18)
    cv.add('#ffa860', sm * np.clip((YN - 0.30) / 0.14, 0, 1) * 0.35)
    # the cairn
    cv.over(vgrad('#3a2c26', '#1e1612', 0.86, 1.0), band(0.86, 1.1))
    pal = ['#5e4634', '#70563f', '#4c3a2c', '#7c6248', '#584232']
    rng = cv.rng
    rows = [(0.865, 5, 0.078), (0.795, 4, 0.072), (0.732, 3, 0.064), (0.682, 2, 0.054)]
    k = 0
    for (y, n, r) in rows:
        span = (n - 1) * r * 1.85
        for i in range(n):
            x = 0.5 - span / 2 + i * r * 1.85 + (rng.random() - 0.5) * 0.012
            m = ellp(x, y + (rng.random() - 0.5) * 0.01, r, r * 0.66, (rng.random() - 0.5) * 20)
            cv.shape(m, pal[k % len(pal)], bevel=0.03, gloss=0.15, shadow=0.35, outline=0.6)
            k += 1
    cv.add('#ff8a30', blur(ell(0.5, 0.69, 0.15, 0.05), 0.03) * 0.55)
    K.flame(cv, 0.5, 0.67, 0.36)
    return fin(cv, 'azure')


def hz_tech_tokens_and_seals():
    cv = Canvas(70102)
    K.parchment(cv, '#e4d0a2')
    clay = '#b5633c'
    sm = spoly([(0.10, 0.57), (0.30, 0.545), (0.55, 0.555), (0.80, 0.54), (0.91, 0.57), (0.905, 0.82), (0.70, 0.845),
                (0.45, 0.835), (0.20, 0.85), (0.095, 0.82)], 4)
    cv.shape(sm, tex(cv, clay, 30, 0.18), bevel=0.035, gloss=0.15, shadow=0.45, grad=0.15)
    imp = union(line([(0.13, 0.60), (0.87, 0.59)], 0.014), line([(0.13, 0.81), (0.87, 0.80)], 0.014))
    for i, x in enumerate(np.linspace(0.21, 0.79, 5)):
        if i % 2 == 0:
            imp = union(imp, X.figure(x, 0.785, 0.165, arm='out' if i == 2 else None))
        else:
            imp = union(imp, ell(x, 0.715, 0.055, 0.028),
                        lines([((x - 0.04, 0.72), (x - 0.045, 0.78)), ((x - 0.015, 0.725), (x - 0.02, 0.78)),
                               ((x + 0.02, 0.725), (x + 0.02, 0.78)), ((x + 0.04, 0.72), (x + 0.045, 0.78))], 0.012),
                        ell(x + 0.064, 0.685, 0.02, 0.017),
                        line([(x + 0.06, 0.672), (x + 0.05, 0.645), (x + 0.07, 0.63)], 0.009))
    cv.shape(imp * sm, darken(clay, 0.32), bevel=0.007, depth=-1.3, gloss=0.0, shadow=0, outline=0.2, ow=0.004)
    # the cylinder seal, lying above the strip it has rolled out
    sx0, sx1, sy0, sy1 = 0.22, 0.78, 0.22, 0.44
    cy = (sy0 + sy1) / 2
    bodym = rrect(sx0, sy0, sx1, sy1, 0.03)
    cv.mul(blur(shift(bodym, 0.02, 0.06), 0.03), 0.35)
    stone = '#6f8c74'
    cv.shape(bodym, tex(cv, stone, 26, 0.18), bevel=0.10, depth=1.0, gloss=0.45, shadow=0.3, grad=0)
    carv = Z()
    for i, x in enumerate(np.linspace(0.31, 0.67, 4)):
        if i % 2 == 0:
            carv = union(carv, X.figure(x, 0.41, 0.15))
        else:
            carv = union(carv, ell(x, 0.35, 0.045, 0.024), lines([((x - 0.03, 0.36), (x - 0.03, 0.40)), ((x + 0.03, 0.36), (x + 0.03, 0.40))], 0.01),
                         ell(x + 0.05, 0.325, 0.017, 0.014))
    carv = union(carv, line([(sx0 + 0.03, 0.245), (sx1 - 0.03, 0.245)], 0.008), line([(sx0 + 0.03, 0.418), (sx1 - 0.03, 0.418)], 0.008))
    carv = carv * ell(0.5, cy, 0.24, 0.2)
    cv.shape(carv * bodym, darken(stone, 0.35), bevel=0.005, depth=-1.2, gloss=0, shadow=0, outline=0.15, ow=0.003)
    end = ellp(sx1 - 0.012, cy, 0.034, 0.104)
    cv.shape(end, lighten(stone, 0.12), bevel=0.012, gloss=0.4, shadow=0, outline=0.5)
    cv.shape(ell(sx1 - 0.012, cy, 0.012, 0.03), '#1e2620', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    # the cord through the bore
    cv.shape(sline([(sx1 - 0.012, cy), (0.86, cy + 0.03), (0.90, cy - 0.04), (0.87, 0.16)], 0.012), '#c8a870', bevel=0.004, shadow=0.25, outline=0.45)
    return fin(cv, 'azure')


def hz_tech_the_codex():
    cv = Canvas(70103)
    K.parchment(cv, '#d8c294')
    x0, x1, y0, y1 = 0.36, 0.83, 0.26, 0.88
    tx, ty = -0.19, -0.10
    leather = '#7a4526'
    outline_ = poly([(x0 + tx, y0 + ty), (x1 + tx, y0 + ty), (x1, y0), (x1, y1), (x0, y1), (x0 + tx, y1 + ty)])
    cv.mul(blur(shift(outline_, 0.03, 0.035), 0.03), 0.45)
    # spine
    spine = poly([(x0, y0), (x0 + tx, y0 + ty), (x0 + tx, y1 + ty), (x0, y1)])
    lt = tex(cv, leather, 40, 0.25)
    cv.shape(spine, lt * hgrad('#6a6a6a', '#ffffff', x0 + tx, x0) ** 0.5, bevel=0.04, gloss=0.35, grad=0)
    bm = Z()
    for f in (0.18, 0.38, 0.58, 0.78):
        ya = y0 + (y1 - y0) * f
        bm = union(bm, poly([(x0, ya - 0.016), (x0 + tx, ya + ty - 0.016), (x0 + tx, ya + ty + 0.016), (x0, ya + 0.016)]))
    cv.shape(bm * spine, darken(leather, 0.1), bevel=0.012, gloss=0.55, shadow=0.35, outline=0.5)
    # top: boards and cream page edges
    top = poly([(x0, y0), (x1, y0), (x1 + tx, y0 + ty), (x0 + tx, y0 + ty)])
    cv.shape(top, darken(leather, 0.15), bevel=0.006, gloss=0.2, shadow=0, outline=0.55)
    a, b = 0.13, 0.87
    pg = poly([(x0 + tx * a + 0.012, y0 + ty * a), (x1 + tx * a - 0.022, y0 + ty * a), (x1 + tx * b - 0.022, y0 + ty * b),
               (x0 + tx * b + 0.012, y0 + ty * b)])
    cv.shape(pg, '#f0e2bc', bevel=0.004, gloss=0.1, shadow=0, outline=0.3)
    pl = Z()
    for k in range(1, 7):
        t = a + (b - a) * k / 7.0
        pl = union(pl, line([(x0 + tx * t + 0.014, y0 + ty * t), (x1 + tx * t - 0.024, y0 + ty * t)], 0.003, round_caps=False))
    cv.mul(pl * pg, 0.25)
    # front board
    front = rect(x0, y0, x1, y1)
    cv.shape(front, lt, bevel=0.03, gloss=0.3, shadow=0)
    fr = sub(rect(x0 + 0.045, y0 + 0.045, x1 - 0.045, y1 - 0.045), rect(x0 + 0.058, y0 + 0.058, x1 - 0.058, y1 - 0.058))
    cv.shape(fr, darken(leather, 0.2), bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.2)
    cx_, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
    lz = sub(poly([(cx_, cy_ - 0.17), (cx_ + 0.12, cy_), (cx_, cy_ + 0.17), (cx_ - 0.12, cy_)]),
             poly([(cx_, cy_ - 0.15), (cx_ + 0.10, cy_), (cx_, cy_ + 0.15), (cx_ - 0.10, cy_)]))
    cv.shape(lz, darken(leather, 0.2), bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.2)
    brass = '#dcae46'
    for (bx, by) in ((x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05), (x0 + 0.05, y1 - 0.05), (x1 - 0.05, y1 - 0.05)):
        cv.shape(ell(bx, by, 0.026), brass, bevel=0.014, gloss=0.8, shadow=0.35, outline=0.55)
    cv.shape(ell(cx_, cy_, 0.04), brass, bevel=0.02, gloss=0.8, shadow=0.35, outline=0.55)
    # two clasps over the fore-edge
    for yc in (y0 + 0.19, y1 - 0.19):
        cv.shape(rect(x1 - 0.12, yc - 0.03, x1 + 0.03, yc + 0.03), '#5a3018', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.5)
        cm = union(rrect(x1 - 0.10, yc - 0.036, x1 + 0.035, yc + 0.036, 0.01), ell(x1 - 0.10, yc, 0.036))
        cv.shape(cm, brass, bevel=0.016, gloss=0.8, shadow=0.35, outline=0.6)
        cv.shape(ell(x1 - 0.10, yc, 0.013), darken(brass, 0.35), bevel=0.004, depth=-1, shadow=0, outline=0.3)
    return fin(cv, 'azure')


def _glyph(rng, x, y, s):
    """A cluster of short brush strokes that suggests a carved character (never a real letter)."""
    segs = []
    n = 3 + int(rng.integers(0, 3))
    segs.append(((x - s * 0.8, y - s * (0.4 + 0.3 * rng.random())), (x + s * 0.8, y - s * (0.4 + 0.3 * rng.random()))))
    segs.append(((x + s * (rng.random() - 0.5) * 0.6, y - s), (x + s * (rng.random() - 0.5) * 0.6, y + s)))
    for _ in range(n - 2):
        k = rng.random()
        if k < 0.35:
            yy = y + s * (rng.random() * 1.4 - 0.4)
            segs.append(((x - s * 0.7, yy), (x + s * 0.6, yy)))
        elif k < 0.7:
            xx = x + s * (rng.random() * 1.4 - 0.7)
            segs.append(((xx, y - s * 0.2), (xx, y + s * 0.9)))
        else:
            sg = 1 if rng.random() < 0.5 else -1
            segs.append(((x, y), (x + sg * s * 0.8, y + s * 0.9)))
    return segs


def hz_tech_woodblock_printing():
    cv = Canvas(70104)
    K.parchment(cv, '#d6c49c')
    ang, cx, cy = 5, 0.5, 0.49
    blk = rot(rrect(0.13, 0.19, 0.87, 0.79, 0.02), ang, cx, cy)
    cv.shape(blk, grain_field(cv, '#d8b078', 90, k=0.3), bevel=0.03, gloss=0.2, shadow=0.5, grad=0.1)
    field = rot(rect(0.19, 0.25, 0.81, 0.73), ang, cx, cy)
    cv.shape(field, grain_field(cv, '#b08650', 90, k=0.3), bevel=0.012, depth=-1.2, shadow=0, outline=0.35, gloss=0)
    segs = []
    for c in range(5):
        for r in range(4):
            segs += _glyph(cv.rng, 0.27 + c * 0.115, 0.32 + r * 0.115, 0.036)
    gm = rot(lines(segs, 0.016), ang, cx, cy)
    cv.shape(gm * field, '#141012', bevel=0.006, gloss=0.7, shadow=0.3, outline=0.25, ow=0.004)
    cv.add('#ffffff', np.clip(gm - shift(gm, 0.004, 0.004), 0, 1) * field * 0.25)
    # the ink brush lying across the block
    hstart, hend = (0.31, 0.73), (0.88, 0.25)
    cv.mul(blur(shift(line([hstart, hend], 0.045), 0.02, 0.035), 0.018), 0.45)
    handle = line([hstart, hend], 0.040)
    cv.shape(handle, hgrad('#e0bc6a', '#b88a3a', 0.3, 0.9), bevel=0.018, gloss=0.6, shadow=0, outline=0.6)
    nodes = Z()
    for t in (0.3, 0.62, 0.9):
        p = (hstart[0] + (hend[0] - hstart[0]) * t, hstart[1] + (hend[1] - hstart[1]) * t)
        nodes = union(nodes, rot(rect(p[0] - 0.006, p[1] - 0.03, p[0] + 0.006, p[1] + 0.03), 40, p[0], p[1]))
    cv.mul(nodes * handle, 0.35)
    fer = line([(0.29, 0.745), (0.335, 0.71)], 0.048)
    cv.shape(fer, '#3a2a1e', bevel=0.012, gloss=0.4, shadow=0, outline=0.6)
    tip = blade([(0.30, 0.74), (0.24, 0.79), (0.19, 0.84), (0.15, 0.875)], 0.052, 0.004)
    cv.shape(tip, '#0e0c0c', bevel=0.016, gloss=0.7, shadow=0.3, outline=0.5)
    return fin(cv, 'azure')


def hz_tech_semaphore_lines():
    cv = Canvas(70105)
    K.sky(cv, 'day', horizon=1.0, clouds=0.5)
    cv.shape(rect(0.47, 0.40, 0.53, 1.05), grain_field(cv, '#4a3626', 120, vertical=True, k=0.3), bevel=0.014, gloss=0.25, shadow=0.3)
    rungs = rects([(0.452, y, 0.548, y + 0.01) for y in np.arange(0.54, 1.0, 0.075)])
    cv.shape(rungs, '#3a2a1e', bevel=0.003, shadow=0.2, outline=0.4, ow=0.005)
    # control lines from the arms down the mast
    cv.over('#2a2420', lines([((0.24, 0.41), (0.49, 0.64)), ((0.76, 0.41), (0.51, 0.64))], 0.007) * 0.6)
    mech(cv, 0.5, 0.41, 0.54, 125, -55, reg=0, col='#1b1714', th=0.066)
    return fin(cv, 'azure')


def hz_tech_typewriter():
    cv = Canvas(70106)
    K.interior(cv, '#18222e', '#4a6074', cy=0.40)
    cv.over(vgrad('#6a4a30', '#3a2618', 0.88, 1.0), band(0.88, 1.1))
    blk = '#18181c'
    gold = '#e2b84e'
    # paper in the machine
    cv.shape(rect(0.33, 0.09, 0.67, 0.33), '#f6f2e6', bevel=0.008, gloss=0.1, shadow=0.35)
    cv.mul(rects([(0.37, y, 0.63 - (0.1 if i == 2 else 0), y + 0.006) for i, y in enumerate((0.17, 0.21, 0.25))]), 0.18)
    # frame
    bodym = poly([(0.20, 0.37), (0.80, 0.37), (0.90, 0.88), (0.10, 0.88)])
    cv.shape(bodym, blk, bevel=0.03, gloss=0.35, shadow=0.45)
    # typebar basket: a half disc of radiating bars
    cav = ell(0.5, 0.57, 0.25, 0.15) * band(0.40, 0.57)
    cv.shape(cav, '#0a0a0c', bevel=0.02, depth=-1.2, gloss=0, shadow=0, outline=0.4)
    bars = Z()
    for a in np.linspace(195, 345, 17):
        r_ = math.radians(a)
        bars = union(bars, line([(0.5 + 0.06 * math.cos(r_), 0.57 + 0.04 * math.sin(r_)), (0.5 + 0.235 * math.cos(r_), 0.57 + 0.14 * math.sin(r_))], 0.007))
    cv.shape(bars * cav, '#b8bcc4', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.3, ow=0.003)
    cv.shape(ell(0.5, 0.565, 0.05, 0.022), '#6a6a72', bevel=0.008, gloss=0.6, shadow=0)
    # gold pinstripes and flourishes on the frame
    gs = union(line([(0.205, 0.395), (0.795, 0.395)], 0.006), line([(0.12, 0.865), (0.88, 0.865)], 0.006),
               line([(0.205, 0.395), (0.115, 0.865)], 0.006), line([(0.795, 0.395), (0.885, 0.865)], 0.006),
               arc(0.205, 0.48, 0.035, 0.03, 200, 520, 0.006), arc(0.795, 0.48, 0.035, 0.03, 20, 340, 0.006))
    cv.shape(gs, gold, bevel=0.002, gloss=0.6, shadow=0, outline=0.2, ow=0.003)
    # platen / carriage
    cv.shape(rrect(0.13, 0.29, 0.87, 0.385, 0.047), vgrad('#3a3a42', '#0c0c10', 0.29, 0.385), bevel=0.045, gloss=0.7, shadow=0.35, grad=0)
    cv.over(gold, rect(0.20, 0.372, 0.80, 0.378) * 0.8)
    for x in (0.105, 0.895):
        cv.shape(ellp(x, 0.337, 0.035, 0.055), '#222228', bevel=0.02, gloss=0.7, shadow=0.3)
    cv.shape(sline([(0.13, 0.31), (0.07, 0.27), (0.05, 0.22)], 0.016), '#c8ccd2', bevel=0.006, gloss=0.8, shadow=0.3)
    # keys: four rows of round white keys stepping down to the front
    rows = [(0.615, 7, 0.026, 0.27), (0.68, 8, 0.028, 0.24), (0.745, 8, 0.030, 0.20), (0.81, 7, 0.032, 0.19)]
    for (y, n, r, half) in rows:
        xs = np.linspace(0.5 - (0.5 - half), 0.5 + (0.5 - half), n) if n == 0 else np.linspace(half, 1 - half, n)
        km = ells([(x, y, r, r * 0.78) for x in xs])
        cv.shape(km, '#9aa0a8', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.55, ow=0.005)
        cv.shape(ells([(x, y - 0.003, r * 0.74, r * 0.56) for x in xs]), '#f6f4ee', bevel=0.008, gloss=0.5, shadow=0, outline=0.3, ow=0.003)
    cv.shape(rrect(0.30, 0.852, 0.70, 0.872, 0.01), '#d8d4ca', bevel=0.006, gloss=0.5, shadow=0.3)
    return fin(cv, 'azure')


def hz_tech_packet_switching():
    cv = Canvas(70107)
    cv.fill(rgrad(0.5, 0.45, 0.78, '#123c6c', '#050f24'))
    gl = lines([((x, -0.1), (x, 1.1)) for x in np.arange(0.0, 1.01, 0.1)] + [((-0.1, y), (1.1, y)) for y in np.arange(0.0, 1.01, 0.1)], 0.003)
    cv.add('#3fa0ff', gl * 0.06)
    nodes = [(0.20, 0.76), (0.81, 0.72), (0.56, 0.20)]
    green = '#3fe08a'
    X.network(cv, nodes, [(0, 1), (1, 2), (2, 0)], col=green, node=0.072, w=0.02)
    # the packet travelling from the lower-left node to the top one
    px, py = 0.375, 0.49
    trail = Z()
    for k in range(1, 4):
        t = 0.5 - 0.11 * k
        x, y = 0.20 + (0.56 - 0.20) * t, 0.76 + (0.20 - 0.76) * t
        trail = union(trail, ell(x, y, 0.03 - 0.006 * k, soft=2.0))
    cv.glow(trail, '#c8ffe0', 0.02, 0.6)
    P = T(px, py, 12)
    env = poly([P(-0.13, -0.085), P(0.13, -0.085), P(0.13, 0.085), P(-0.13, 0.085)])
    cv.glow(env, '#bfffe0', 0.04, 0.6)
    cv.shape(env, '#f6f9fb', bevel=0.012, gloss=0.3, shadow=0.45, outline=0.6)
    fl = lines([(P(-0.125, -0.08), P(0.0, 0.015), P(0.125, -0.08)), (P(-0.125, 0.08), P(-0.03, 0.0)), (P(0.125, 0.08), P(0.03, 0.0))], 0.01)
    cv.over('#7a8a96', fl * env * 0.9)
    return fin(cv, 'azure')


def hz_tech_hypertext():
    cv = Canvas(70108)
    cv.fill(vgrad('#3e6098', '#18284a'))
    cv.add('#6fa0ff', ell(0.5, 0.4, 0.5, soft=40) * 0.15)
    # first page
    p1 = rect(0.10, 0.25, 0.50, 0.85)
    cv.shape(p1, '#fbfbf8', bevel=0.01, gloss=0.1, shadow=0.5)
    tl = []
    for k in range(9):
        y = 0.32 + k * 0.058
        if k == 2:
            tl.append((0.15, y, 0.24, y + 0.018))
        else:
            tl.append((0.15, y, 0.45 - (0.08 if k in (4, 8) else 0.0), y + 0.018))
    cv.over('#9aa0aa', rects(tl) * 0.9)
    link = rect(0.265, 0.436, 0.45, 0.456)
    cv.over('#1e64e0', link)
    cv.over('#1e64e0', rect(0.265, 0.464, 0.45, 0.471))
    # second page, behind on the right
    P = T(0.73, 0.64, -7)
    p2 = poly([P(-0.17, -0.24), P(0.17, -0.24), P(0.17, 0.24), P(-0.17, 0.24)])
    cv.shape(p2, '#f4f6f8', bevel=0.01, gloss=0.1, shadow=0.5)
    hb = poly([P(-0.13, -0.20), P(0.13, -0.20), P(0.13, -0.15), P(-0.13, -0.15)])
    cv.over('#2a5ab8', hb)
    l2 = Z()
    for k in range(6):
        v = -0.10 + k * 0.055
        l2 = union(l2, line([P(-0.13, v), P(0.13 - (0.07 if k == 5 else 0), v)], 0.016, round_caps=False))
    cv.over('#a4aab2', l2 * p2 * 0.9)
    # the leap: an arc from the link to the second page
    pts = bez((0.45, 0.43), (0.62, -0.02), (0.705, 0.36), 40)
    am = line(pts, 0.024)
    cv.glow(am, '#6fc0ff', 0.03, 0.8)
    cv.shape(am, '#3a9aff', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.5)
    ex, ey = pts[-1]
    dx, dy = ex - pts[-4][0], ey - pts[-4][1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    tip = (ex + ux * 0.05, ey + uy * 0.05)
    head = poly([tip, (ex - uy * 0.045, ey + ux * 0.045), (ex + uy * 0.045, ey - ux * 0.045)])
    cv.shape(head, '#3a9aff', bevel=0.01, gloss=0.5, shadow=0.3, outline=0.5)
    cv.glow(ell(0.45, 0.445, 0.02), '#6fc0ff', 0.02, 0.6)
    return fin(cv, 'azure')


def hz_tech_interplanetary_internet():
    cv = Canvas(70109)
    cv.fill(vgrad('#020308', '#080c1a'))
    starfield(cv, 40, 0.9, big=2)
    K.planet(cv, 0.78, 0.22, 0.095, 'mars')
    cv.over(vgrad('#202228', '#0a0b0e', 0.84, 1.0), ell(0.5, 1.6, 1.3, 0.76))
    # pedestal
    cv.shape(poly([(0.26, 0.93), (0.33, 0.70), (0.41, 0.70), (0.48, 0.93)]), '#9aa4b0', bevel=0.016, gloss=0.4, shadow=0.3)
    cv.shape(rect(0.22, 0.90, 0.52, 0.95), '#5a626e', bevel=0.008, shadow=0.2)
    bowl(cv, 0.37, 0.58, 0.27, k=0.52, ang=-45, axis=(-0.55, 0.55), col='#f2f4f6', back='#8f98a4', lw=0.014)
    fx, fy = 0.37 + 0.55 * 0.27 * 0.55, 0.58 - 0.55 * 0.27 * 0.55
    ex, ey = 0.78 - 0.085, 0.22 + 0.06
    n = 7
    dm = Z()
    for i in range(1, n):
        t = i / float(n)
        dm = union(dm, ell(fx + (ex - fx) * t, fy + (ey - fy) * t, 0.011))
    cv.glow(dm, '#ffe0c8', 0.02, 0.7)
    cv.add('#ffffff', dm)
    return fin(cv, 'azure')


# ============================================================== ordinary buildings
def hz_signal_drums():
    cv = Canvas(70110)
    cv.fill(vgrad('#b8582e', '#f4c47a', 0.0, 0.78))
    cv.add('#ffe0a0', ell(0.5, 0.78, 0.4, 0.2, soft=30) * 0.5)
    hill_layer(cv, [(XMIN - 0.1, 0.78), (0.3, 0.77), (0.7, 0.79), (XMAX + 0.1, 0.78)], '#7a5a30')
    cv.mul(blur(ell(0.5, 0.86, 0.30, 0.06), 0.03), 0.5)
    cx, top, bot, R, rw = 0.5, 0.20, 0.80, 0.20, 0.085
    mid, half = (top + bot) / 2, (bot - top) / 2
    kk = 0.30
    rr = lambda y: rw + (R - rw) * ((y - mid) / half) ** 2
    ys = np.linspace(top, bot, 40)
    prof = [(cx - rr(y), y) for y in ys] + [(cx + rr(y), y) for y in ys[::-1]]
    bodym = union(poly(prof), ell(cx, bot, R, R * kk))
    wood = '#6e3618'
    cv.shape(bodym, grain_field(cv, wood, 140, vertical=True, k=0.3), bevel=0.06, depth=1.2, gloss=0.3, shadow=0.45)
    # carved bands near both rims
    for y in (top + 0.07, bot - 0.07):
        cv.shape(arc(cx, y, rr(y) * 0.98, rr(y) * kk, 5, 175, 0.022) * bodym, '#5a2c14', bevel=0.006, gloss=0.3, shadow=0, outline=0.3)
    # tension cords from head to head
    cords = []
    for th in np.linspace(-78, 78, 13):
        s_, c_ = math.sin(math.radians(th)), math.cos(math.radians(th))
        cords.append([(cx + rr(y) * s_, y + rr(y) * kk * c_) for y in np.linspace(top, bot, 24)])
    cm = lines(cords, 0.011)
    cv.shape(cm * bodym, '#e2c08a', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.45, ow=0.005)
    # waist ties
    wt = union(*[arc(cx, mid + dy, rw * 1.05, rw * kk, 0, 180, 0.012) for dy in (-0.03, -0.01, 0.01, 0.03)])
    cv.shape(wt, '#c8964a', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.4, ow=0.005)
    # the top head
    cv.shape(ell(cx, top, R + 0.012, R * kk + 0.01), '#4a2412', bevel=0.01, gloss=0.3, shadow=0.2)
    cv.shape(ell(cx, top, R - 0.004, R * kk - 0.004), tex(cv, '#e6c88e', 30, 0.15), bevel=0.014, gloss=0.2, shadow=0, outline=0.4)
    cv.shape(arc(cx, bot, R + 0.008, R * kk + 0.006, 5, 175, 0.02), '#4a2412', bevel=0.006, gloss=0.3, shadow=0.1)
    # two curved sticks crossed before it
    for sg in (-1, 1):
        pts = bez((0.5 - sg * 0.34, 0.95), (0.5 + sg * 0.02, 0.76), (0.5 + sg * 0.20, 0.66), 20)
        pts += bez((0.5 + sg * 0.20, 0.66), (0.5 + sg * 0.27, 0.615), (0.5 + sg * 0.25, 0.575), 8)[1:]
        cv.shape(line(pts, 0.032), '#c88a30', bevel=0.012, gloss=0.5, shadow=0.45, outline=0.6)
    return fin(cv, 'bronze')


def hz_sealed_storehouse():
    cv = Canvas(70111)
    cv.fill(tex(cv, '#a8764a', 14, 0.18))
    cv.mul(vmask(0.0, 1.0) * 0.25, 1.0)
    mort = Z()
    segs = []
    for r in range(17):
        y = r * 0.06
        segs.append(((XMIN, y), (XMAX, y)))
        off = 0.06 if r % 2 else 0.0
        for x in np.arange(XMIN + off, XMAX, 0.12):
            segs.append(((x, y), (x, y + 0.06)))
    mort = lines(segs, 0.006)
    cv.mul(mort, 0.3)
    cv.add('#ffffff', shift(mort, 0.003, 0.003) * (1 - mort) * 0.08)
    # doorway: wooden lintel, deep reveal, plank door
    cv.shape(rect(0.30, 0.20, 0.70, 0.89), '#2e1e14', bevel=0.02, depth=-1.2, gloss=0, shadow=0, outline=0.5)
    door = rect(0.335, 0.235, 0.665, 0.89)
    cv.shape(door, grain_field(cv, '#6a4426', 160, vertical=True, k=0.3), bevel=0.01, gloss=0.2, shadow=0.35)
    cv.mul(rects([(x - 0.003, 0.24, x + 0.003, 0.89) for x in (0.415, 0.5, 0.585)]) * door, 0.45)
    cv.shape(rects([(0.345, 0.33, 0.655, 0.36), (0.345, 0.73, 0.655, 0.76)]), '#5a361e', bevel=0.006, gloss=0.2, shadow=0.3)
    cv.shape(rect(0.25, 0.155, 0.75, 0.225), grain_field(cv, '#7a5230', 200, k=0.3), bevel=0.012, gloss=0.25, shadow=0.45)
    # ground
    cv.over(vgrad('#7a5638', '#4a3020', 0.89, 1.0), band(0.89, 1.1))
    # pegs and cord
    cv.shape(ell(0.60, 0.53, 0.022), '#3a2414', bevel=0.008, gloss=0.4, shadow=0.35)
    cv.shape(ell(0.80, 0.53, 0.022), '#3a2414', bevel=0.008, gloss=0.4, shadow=0.35)
    cord = lines([((0.60, 0.52), (0.80, 0.52)), ((0.60, 0.545), (0.80, 0.54)), ((0.60, 0.53), (0.66, 0.60), (0.64, 0.66)),
                  ((0.80, 0.53), (0.74, 0.60), (0.77, 0.67))], 0.011)
    cv.shape(cord, '#d8b874', bevel=0.004, gloss=0.4, shadow=0.35, outline=0.5, ow=0.005)
    # the clay sealing over the knot
    lump = spoly([(0.62, 0.48), (0.70, 0.455), (0.78, 0.475), (0.80, 0.545), (0.76, 0.605), (0.68, 0.61), (0.615, 0.575)], 4)
    cv.shape(lump, tex(cv, '#9a9a72', 40, 0.2), bevel=0.03, gloss=0.25, shadow=0.45, outline=0.6)
    sealband = rect(0.63, 0.505, 0.785, 0.56) * lump
    cv.shape(sealband, '#8a8a64', bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.2)
    fm = union(*[X.figure(x, 0.555, 0.045) for x in (0.655, 0.705, 0.755)])
    cv.shape(fm * sealband, '#5e5e44', bevel=0.002, depth=-1, gloss=0, shadow=0, outline=0.1)
    # sealed jars
    for (x, base, h, c) in ((0.13, 0.95, 0.36, '#b86a3e'), (0.25, 0.96, 0.24, '#a85e36'), (0.90, 0.96, 0.30, '#b4683c')):
        jm = union(ell(x, base - h * 0.45, h * 0.30, h * 0.40), poly([(x - h * 0.10, base - h * 0.8), (x + h * 0.10, base - h * 0.8),
                                                                      (x + h * 0.14, base - h * 0.6), (x - h * 0.14, base - h * 0.6)]),
                   ell(x, base - h * 0.08, h * 0.14, h * 0.08))
        cv.shape(jm, tex(cv, c, 30, 0.15), bevel=h * 0.18, gloss=0.3, shadow=0.45, outline=0.6)
        cap = ell(x, base - h * 0.82, h * 0.16, h * 0.08)
        cv.shape(cap, '#8a9474', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.55)
        cv.shape(ell(x, base - h * 0.84, h * 0.06, h * 0.04), '#6a7458', bevel=0.004, depth=-1, shadow=0, outline=0.2)
    return fin(cv, 'bronze')


def hz_parchment_maker():
    cv = Canvas(70112)
    K.interior(cv, '#3a2a1c', '#8a6c4a', cx=0.42, cy=0.42)
    cv.over(vgrad('#5a4230', '#2e2016', 0.86, 1.0), band(0.86, 1.1))
    wood = '#a8743c'
    x0, y0, x1, y1, bw = 0.08, 0.10, 0.72, 0.84, 0.05
    frm = union(sub(rect(x0, y0, x1, y1), rect(x0 + bw, y0 + bw, x1 - bw, y1 - bw)), rect(x0 + 0.01, y1 - 0.01, x0 + bw - 0.01, 0.95),
                rect(x1 - bw + 0.01, y1 - 0.01, x1 - 0.01, 0.95))
    cv.shape(frm, grain_field(cv, wood, 110, k=0.3), bevel=0.018, gloss=0.3, shadow=0.45)
    cx_, cy_ = 0.40, 0.47
    skin_pts = [(0.20, 0.22), (0.28, 0.25), (0.40, 0.21), (0.52, 0.25), (0.61, 0.21), (0.58, 0.34), (0.62, 0.47),
                (0.58, 0.60), (0.62, 0.73), (0.52, 0.69), (0.40, 0.74), (0.28, 0.69), (0.18, 0.73), (0.22, 0.60),
                (0.18, 0.47), (0.22, 0.34)]
    # cords: from the skin's points to the frame
    cs = []
    for (px, py) in skin_pts:
        dx, dy = px - cx_, py - cy_
        if abs(dx) * (y1 - y0) > abs(dy) * (x1 - x0):
            ex = x0 + bw - 0.005 if dx < 0 else x1 - bw + 0.005
            ey = py + dy * 0.15
        else:
            ey = y0 + bw - 0.005 if dy < 0 else y1 - bw + 0.005
            ex = px + dx * 0.15
        cs.append(((px, py), (ex, ey)))
    cv.shape(lines(cs, 0.009), '#d8c08a', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.45, ow=0.005)
    skin = spoly(skin_pts, 4)
    st = tex(cv, '#f0e4c6', 12, 0.14)
    cv.shape(skin, st, bevel=0.03, depth=-0.6, gloss=0.15, shadow=0.35, outline=0.5)
    cv.add('#ffffff', ell(0.36, 0.40, 0.12, 0.1, soft=20) * skin * 0.25)
    pegs = ells([(ex, ey, 0.014, 0.014) for (_, (ex, ey)) in cs])
    cv.shape(pegs, '#6a4220', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
    # the crescent knife hanging on its peg
    kx, ky = 0.85, 0.60
    cv.shape(ell(kx, 0.20, 0.018), '#4a2e18', bevel=0.006, gloss=0.4, shadow=0.35)
    cv.shape(line([(kx, 0.21), (kx, 0.43)], 0.008), '#c8a870', bevel=0.003, shadow=0.25, outline=0.4, ow=0.004)
    cv.shape(union(ell(kx, 0.45, 0.032, 0.03), rect(kx - 0.014, 0.45, kx + 0.014, ky - 0.01)), '#7a4a24', bevel=0.012, gloss=0.5, shadow=0.35)
    blade_m = sub(ell(kx, ky, 0.12, 0.11), ell(kx, ky - 0.075, 0.13, 0.115))
    cv.shape(blade_m, hgrad('#e8eef4', '#8a96a2', kx - 0.12, kx + 0.12), bevel=0.012, gloss=0.8, shadow=0.45, outline=0.6)
    return fin(cv, 'bronze')


def hz_bindery():
    cv = Canvas(70113)
    K.interior(cv, '#3a2414', '#8a6240', cx=0.42, cy=0.40)
    cv.over(grain_field(cv, '#6a4426', 60, k=0.2) * vgrad('#ffffff', '#9a9a9a', 0.84, 1.0), band(0.84, 1.1))
    wood = '#9a6634'
    # base board
    cv.shape(rrect(0.06, 0.74, 0.66, 0.85, 0.01), grain_field(cv, wood, 120, k=0.3), bevel=0.018, gloss=0.3, shadow=0.45)
    # threaded posts
    for px in (0.13, 0.59):
        pm = rect(px - 0.026, 0.15, px + 0.026, 0.76)
        cv.shape(pm, hgrad('#c08a4a', '#6a4222', px - 0.026, px + 0.026), bevel=0.018, gloss=0.4, shadow=0.4, grad=0)
        th = lines([((px - 0.026, y), (px + 0.026, y - 0.016)) for y in np.arange(0.27, 0.74, 0.024)], 0.005)
        cv.mul(th * pm, 0.35)
    cv.shape(rrect(0.07, 0.17, 0.65, 0.235, 0.012), grain_field(cv, wood, 120, k=0.3), bevel=0.018, gloss=0.3, shadow=0.45)
    for px in (0.13, 0.59):
        cv.shape(union(ell(px, 0.15, 0.04, 0.018), rect(px - 0.02, 0.12, px + 0.02, 0.16)), '#5a3a1e', bevel=0.01, gloss=0.4, shadow=0.3)
    # folded signatures on the board
    sx0, sx1 = 0.20, 0.52
    st = Z()
    for k in range(9):
        y = 0.735 - k * 0.022
        st = union(st, rrect(sx0 + (k % 2) * 0.004, y - 0.022, sx1 - (k % 3) * 0.004, y, 0.009))
    cv.shape(st, '#f2e6c8', bevel=0.008, gloss=0.2, shadow=0.4, outline=0.5)
    cv.mul(lines([((sx0 + 0.005, 0.735 - k * 0.022), (sx1 - 0.005, 0.735 - k * 0.022)) for k in range(1, 9)], 0.003) * st, 0.4)
    # the cords, with the thread wrapped round them on the stack
    cords_x = (0.26, 0.33, 0.40, 0.47)
    cv.shape(rects([(x - 0.006, 0.235, x + 0.006, 0.745) for x in cords_x]), '#e8d6a4', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.45, ow=0.005)
    loops = Z()
    for x in cords_x:
        for k in range(9):
            y = 0.724 - k * 0.022
            loops = union(loops, ell(x, y, 0.014, 0.006))
    cv.shape(loops, '#7a2a20', bevel=0.003, gloss=0.4, shadow=0.15, outline=0.4, ow=0.003)
    # needle and thread on the top signature
    cv.shape(sline([(0.47, 0.537), (0.53, 0.47), (0.58, 0.44)], 0.005), '#7a2a20', bevel=0, shadow=0.2, outline=0.3, ow=0.003)
    cv.shape(line([(0.56, 0.455), (0.64, 0.40)], 0.008), '#d8dde2', bevel=0.003, gloss=0.8, shadow=0.3, outline=0.4, ow=0.004)
    # a finished book, bound in red leather
    red = '#9a2a22'
    sp = poly([(0.69, 0.38), (0.75, 0.40), (0.75, 0.86), (0.69, 0.84)])
    cv.shape(sp, tex(cv, darken(red, 0.15), 40, 0.2), bevel=0.02, gloss=0.4, shadow=0.45)
    bands = polys([[(0.69, y - 0.01), (0.75, y + 0.01), (0.75, y + 0.028), (0.69, y + 0.008)] for y in (0.46, 0.56, 0.66, 0.76)])
    cv.shape(bands * sp, '#c8444a', bevel=0.006, gloss=0.6, shadow=0.25, outline=0.4, ow=0.004)
    cv.over('#e2b84e', polys([[(0.69, y + 0.03), (0.75, y + 0.05), (0.75, y + 0.054), (0.69, y + 0.034)] for y in (0.46, 0.56, 0.66)]) * 0.8)
    cv.shape(poly([(0.69, 0.38), (0.75, 0.40), (0.92, 0.36), (0.86, 0.345)]), '#efe2c0', bevel=0.004, shadow=0, outline=0.45)
    cov = poly([(0.75, 0.40), (0.92, 0.36), (0.92, 0.82), (0.75, 0.86)])
    cv.shape(cov, tex(cv, red, 40, 0.2), bevel=0.018, gloss=0.35, shadow=0.35)
    cv.over('#e2b84e', sub(poly([(0.775, 0.43), (0.895, 0.40), (0.895, 0.79), (0.775, 0.82)]),
                           poly([(0.785, 0.44), (0.885, 0.412), (0.885, 0.78), (0.785, 0.81)])) * 0.85)
    return fin(cv, 'bronze')


def hz_block_printing_house():
    cv = Canvas(70115)
    cv.fill(vgrad('#5a4230', '#8a6a48', 0.0, 0.62))
    cv.img = np.clip(cv.img * (0.92 + 0.16 * noise(cv.rng, 8, 3)[..., None]), 0, 1)
    cv.mul(rects([(x, 0.0, x + 0.02, 0.64) for x in (0.05, 0.94)]), 0.3)
    # printed sheets drying on a line
    cv.shape(sline([(XMIN, 0.08), (0.5, 0.11), (XMAX, 0.08)], 0.005), '#3a2a1e', bevel=0, shadow=0.2, outline=0.3, ow=0.003)
    for x in (0.12, 0.34, 0.56, 0.78):
        pg = rect(x, 0.095, x + 0.15, 0.30)
        cv.shape(pg, '#f0e6cc', bevel=0.006, gloss=0.1, shadow=0.3, outline=0.4)
        cv.over('#3a3230', lines([((x + 0.03 + k * 0.03, 0.13), (x + 0.03 + k * 0.03, 0.27)) for k in range(4)], 0.009) * pg * 0.6)
    # table
    top = poly([(XMIN, 0.66), (XMAX, 0.66), (XMAX, 0.73), (XMIN, 0.73)])
    cv.shape(top, grain_field(cv, '#8a5a32', 150, k=0.25), bevel=0.01, gloss=0.25, shadow=0.4)
    cv.shape(band(0.73, 1.1), vgrad('#5a3a22', '#2a1a10', 0.73, 1.0), bevel=0.01, gloss=0.1, shadow=0)
    # the craftsman behind the table, leaning to his work
    sk = '#d8a47a'
    b = body(cv, (0.27, 0.43), (0.20, 0.70), 0.62, d=1,
             arms=([(0.36, 0.56), (0.47, 0.63)], [(0.40, 0.50), (0.56, 0.585)]),
             cloth='#4a5e7a', skin=sk, sleeve=0.75, head=(0.30, 0.355))
    # the inked block, its sheet, the brush
    cv.shape(poly([(0.42, 0.635), (0.80, 0.635), (0.82, 0.685), (0.40, 0.685)]), '#7a5432', bevel=0.006, gloss=0.2, shadow=0.4)
    cv.shape(poly([(0.43, 0.628), (0.79, 0.628), (0.81, 0.676), (0.41, 0.676)]), '#121012', bevel=0.004, gloss=0.6, shadow=0)
    sheet = poly([(0.48, 0.61), (0.80, 0.612), (0.83, 0.672), (0.47, 0.676)])
    cv.shape(sheet, '#f4ecd6', bevel=0.005, gloss=0.15, shadow=0.3, outline=0.45)
    cv.over('#2a2422', lines([((0.52 + k * 0.05, 0.62), (0.515 + k * 0.05, 0.668)) for k in range(6)], 0.007) * sheet * 0.35)
    hx, hy = 0.56, 0.585
    brush = poly([(hx - 0.07, hy + 0.01), (hx + 0.06, hy + 0.0), (hx + 0.06, hy + 0.03), (hx - 0.07, hy + 0.04)])
    cv.shape(brush, '#5a3e24', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.55)
    cv.shape(poly([(hx - 0.065, hy + 0.035), (hx + 0.055, hy + 0.026), (hx + 0.06, hy + 0.045), (hx - 0.07, hy + 0.052)]), '#c8a868', bevel=0.004, shadow=0, outline=0.4)
    arm_hand = ell(hx, hy - 0.004, 0.026)
    cv.shape(arm_hand, sk, bevel=0.01, gloss=0.2, shadow=0, outline=0.45)
    hd(cv, 0.305, 0.352, 0.058, sk, d=1, expr='serene', hair='topknot', hairc='#1a1410', beard='short', beardc='#2a2018', look=(1, 1))
    # the stack of printed sheets
    for k in range(7):
        y = 0.655 - k * 0.012
        cv.shape(poly([(0.85, y - 0.012), (0.98, y - 0.014), (0.99, y), (0.84, y + 0.002)]), '#f2e8ce', bevel=0.003, gloss=0.1, shadow=0.25, outline=0.4, ow=0.004)
    cv.over('#2a2422', lines([((0.87 + k * 0.025, 0.575), (0.866 + k * 0.025, 0.58)) for k in range(4)], 0.005) * 0.4)
    return fin(cv, 'bronze')


def hz_semaphore_tower():
    cv = Canvas(70118)
    K.sky(cv, 'day', horizon=0.7, clouds=0.4)
    hill_layer(cv, [(XMIN - 0.1, 0.74), (0.2, 0.70), (0.5, 0.74), (XMAX + 0.1, 0.72)], '#7a9a6a', hz=0.4, hazec='#c8dcea')
    hill_layer(cv, [(XMIN - 0.1, 0.96), (0.1, 0.86), (0.35, 0.79), (0.5, 0.775), (0.65, 0.79), (0.9, 0.86), (XMAX + 0.1, 0.96)], '#4f8a3e')
    cx, base = 0.5, 0.80
    w, h = 0.34, 0.27
    cv.shape(rect(cx - w / 2, base - h, cx + w / 2, base + 0.01), tex(cv, '#bdb3a2', 30, 0.2), bevel=0.016, gloss=0.15, shadow=0.35)
    cv.mul(lines([((cx - w / 2, base - h + k * 0.045), (cx + w / 2, base - h + k * 0.045)) for k in range(1, 6)], 0.004) * rect(cx - w / 2, base - h, cx + w / 2, base), 0.2)
    cv.shape(poly([(cx - w * 0.6, base - h + 0.004), (cx, base - h - 0.11), (cx + w * 0.6, base - h + 0.004)]), '#5a5a62', bevel=0.016, gloss=0.25, shadow=0.3)
    cv.shape(union(rect(cx - 0.035, base - 0.13, cx + 0.035, base + 0.01), ell(cx, base - 0.13, 0.035)), '#3a2a20', bevel=0.006, shadow=0, gloss=0.1)
    for x in (cx - 0.11, cx + 0.11):
        cv.shape(rect(x - 0.022, base - 0.20, x + 0.022, base - 0.14), '#2a3040', bevel=0.004, shadow=0, gloss=0.3)
    mtop = 0.23
    cv.shape(rect(cx - 0.02, mtop, cx + 0.02, base - h - 0.08), '#3a2c22', bevel=0.007, gloss=0.25, shadow=0.3)
    mech(cv, cx, mtop + 0.01, 0.44, 90, -45, reg=12, col='#191512', th=0.036)
    return fin(cv, 'bronze')


def hz_typing_pool():
    cv = Canvas(70120)
    fl = tex(cv, '#7e8a7c', 8, 0.12)
    chk = ((np.floor(XN / 0.1) + np.floor(YN / 0.1)) % 2)[..., None]
    cv.fill(np.clip(fl * (0.94 + 0.08 * chk), 0, 1))
    for (cx, cy) in ((0.29, 0.22), (0.71, 0.22), (0.29, 0.50), (0.71, 0.50), (0.29, 0.78), (0.71, 0.78)):
        cv.shape(ell(cx, cy + 0.12, 0.05, 0.035), '#2a2a2e', bevel=0.012, gloss=0.3, shadow=0.35)
        desk = rect(cx - 0.18, cy - 0.10, cx + 0.18, cy + 0.10)
        cv.shape(desk, grain_field(cv, '#8a5a32', 200, vertical=False, k=0.22), bevel=0.012, gloss=0.3, shadow=0.5)
        # paper standing in the machine, then the machine
        cv.shape(rect(cx - 0.05, cy - 0.095, cx + 0.05, cy - 0.035), '#fbfaf4', bevel=0.004, gloss=0.1, shadow=0.35)
        cv.shape(rrect(cx - 0.11, cy - 0.045, cx + 0.11, cy - 0.018, 0.013), '#101012', bevel=0.012, gloss=0.7, shadow=0.35)
        cv.shape(rrect(cx - 0.085, cy - 0.025, cx + 0.085, cy + 0.06, 0.012), '#1c1c20', bevel=0.014, gloss=0.4, shadow=0.4)
        km = ells([(cx - 0.065 + i * 0.026, cy + 0.0 + r * 0.02, 0.0075, 0.0075) for r in range(3) for i in range(6)])
        cv.shape(km, '#ecebe4', bevel=0.003, gloss=0.4, shadow=0, outline=0.3, ow=0.003)
        cv.shape(rect(cx + 0.115, cy - 0.06, cx + 0.165, cy + 0.0), '#f2f0e8', bevel=0.003, gloss=0.1, shadow=0.3, outline=0.4)
    return fin(cv, 'steel')


def hz_packet_exchange():
    cv = Canvas(70122)
    cv.fill(vgrad('#1c2430', '#2e3a4a', 0.0, 0.8))
    floor = band(0.84, 1.1)
    cv.over(vgrad('#4a5462', '#262c36', 0.84, 1.0), floor)
    cv.mul(lines([((x, 0.84), (0.5 + (x - 0.5) * 1.8, 1.0)) for x in np.arange(-0.2, 1.3, 0.12)] + [((XMIN, y), (XMAX, y)) for y in (0.88, 0.94)], 0.004) * floor, 0.35)
    # overhead cable tray
    cv.shape(rect(XMIN - 0.1, 0.05, XMAX + 0.1, 0.09), '#8a929c', bevel=0.008, gloss=0.4, shadow=0.35)
    # cables up out of the top of the cabinet
    cols = ['#3a3a40', '#2a5aa8', '#d8b030', '#5a5a62', '#b83a30', '#2a2a2e']
    for i, c in enumerate(cols):
        x = 0.34 + i * 0.055
        tx = 0.15 + i * 0.14
        cv.shape(sline([(x, 0.22), (x + (tx - x) * 0.15, 0.15), (tx, 0.10), (tx + 0.02, 0.07)], 0.022), c, bevel=0.009, gloss=0.5, shadow=0.35, outline=0.55)
    # the cabinet: front and a sliver of side
    side = poly([(0.68, 0.20), (0.75, 0.23), (0.75, 0.86), (0.68, 0.88)])
    cv.shape(side, '#6a737e', bevel=0.008, gloss=0.2, shadow=0.45)
    front = rect(0.28, 0.20, 0.68, 0.88)
    cv.shape(front, vgrad('#aab2bc', '#7e8892', 0.2, 0.88), bevel=0.016, gloss=0.35, shadow=0.45, grad=0)
    cv.shape(rect(0.31, 0.24, 0.65, 0.53), '#2a3038', bevel=0.008, depth=-1, gloss=0, shadow=0, outline=0.4)
    rng = cv.rng
    for r in range(6):
        for c in range(6):
            x, y = 0.345 + c * 0.055, 0.28 + r * 0.044
            on = rng.random() < 0.62
            col = '#5aff7a' if (r + c) % 3 else '#ffb43a'
            m = ell(x, y, 0.012)
            if on:
                cv.glow(m, col, 0.012, 0.8)
                cv.shape(m, lighten(col, 0.4), bevel=0.004, gloss=0.8, shadow=0, outline=0.35, ow=0.003)
            else:
                cv.shape(m, darken(col, 0.65), bevel=0.004, gloss=0.4, shadow=0, outline=0.35, ow=0.003)
    sw = Z()
    for c in range(7):
        x = 0.33 + c * 0.048
        sw = union(sw, rect(x - 0.008, 0.58, x + 0.008, 0.61), line([(x, 0.59), (x + 0.01, 0.565)], 0.009))
    cv.shape(sw, '#d8dde2', bevel=0.003, gloss=0.7, shadow=0.3, outline=0.45, ow=0.004)
    vm = rects([(0.32, y, 0.64, y + 0.012) for y in np.arange(0.68, 0.85, 0.03)])
    cv.mul(vm, 0.5)
    cv.shape(rect(0.62, 0.62, 0.645, 0.70), '#3a3e44', bevel=0.004, gloss=0.6, shadow=0.2)
    return fin(cv, 'steel')


def hz_web_publishing_house():
    cv = Canvas(70124)
    cv.fill(vgrad('#c8d2dc', '#9aa8b8', 0.0, 0.8))
    cv.over(vgrad('#8a7a6a', '#5a4c40', 0.78, 1.0), band(0.78, 1.1))
    # monitor (beige CRT)
    cv.shape(poly([(0.30, 0.83), (0.54, 0.83), (0.50, 0.74), (0.34, 0.74)]), '#c8c0aa', bevel=0.01, gloss=0.3, shadow=0.45)
    cv.shape(poly([(0.20, 0.30), (0.64, 0.30), (0.60, 0.70), (0.24, 0.70)]), '#a89e88', bevel=0.02, gloss=0.2, shadow=0.45)
    cv.shape(rrect(0.08, 0.14, 0.76, 0.74, 0.03), '#ddd6c0', bevel=0.022, gloss=0.35, shadow=0.5)
    scr = rrect(0.13, 0.19, 0.71, 0.66, 0.02)
    cv.shape(scr, '#1a1e24', bevel=0.012, depth=-1, gloss=0, shadow=0, outline=0.5)
    pg = rrect(0.145, 0.205, 0.695, 0.645, 0.012)
    cv.over('#f8f9fb', pg)
    cv.over('#2a5ab8', rect(0.145, 0.205, 0.695, 0.27) * pg)
    cv.over('#e8eef6', rect(0.16, 0.22, 0.30, 0.255) * 0.9)
    # a picture block: sky and hills
    pic = rect(0.17, 0.30, 0.39, 0.46)
    cv.over(vgrad('#6fb0ec', '#cfe6f8', 0.30, 0.40), pic)
    cv.over('#4a9a4a', pic * poly([(0.17, 0.42), (0.24, 0.38), (0.31, 0.41), (0.39, 0.37), (0.39, 0.46), (0.17, 0.46)]))
    cv.over('#ffe08a', ell(0.34, 0.33, 0.016) * pic)
    tl = rects([(0.42, y, 0.67 - (0.05 if k % 3 == 2 else 0), y + 0.014) for k, y in enumerate(np.arange(0.30, 0.46, 0.032))] +
               [(0.17, y, 0.67 - (0.1 if k == 2 else 0), y + 0.014) for k, y in enumerate(np.arange(0.49, 0.62, 0.032))])
    cv.over('#9aa2ac', tl)
    lk = rects([(0.42, 0.364, 0.56, 0.378), (0.17, 0.553, 0.30, 0.567), (0.48, 0.585, 0.62, 0.599)])
    cv.over('#1e5ae0', lk)
    cv.over('#1e5ae0', rects([(0.42, 0.381, 0.56, 0.385), (0.17, 0.570, 0.30, 0.574), (0.48, 0.602, 0.62, 0.606)]))
    cv.add('#ffffff', poly([(0.15, 0.21), (0.40, 0.21), (0.20, 0.50), (0.15, 0.50)], soft=6) * 0.12)
    cv.shape(ell(0.66, 0.70, 0.012), '#5ad06a', bevel=0.004, gloss=0.8, shadow=0, outline=0.3)
    # the printed pages beside it
    for k in range(8):
        y = 0.86 - k * 0.012
        cv.shape(poly([(0.77, y - 0.30), (0.95, y - 0.31), (0.96, y), (0.78, y + 0.004)]), '#fbfbf8', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.4, ow=0.004)
    tp = poly([(0.77, 0.476), (0.95, 0.466), (0.96, 0.776), (0.78, 0.78)])
    cv.over('#2a5ab8', poly([(0.79, 0.49), (0.94, 0.482), (0.94, 0.51), (0.79, 0.518)]) * tp)
    cv.over('#6fa8e0', poly([(0.79, 0.53), (0.86, 0.527), (0.86, 0.60), (0.79, 0.603)]) * tp)
    cv.over('#a4aab2', lines([((0.87, 0.54 + k * 0.028), (0.94, 0.536 + k * 0.028)) for k in range(3)] +
                             [((0.80, 0.63 + k * 0.03), (0.945, 0.625 + k * 0.03)) for k in range(4)], 0.009) * tp)
    return fin(cv, 'steel')


def hz_deep_space_ground_station():
    cv = Canvas(70125)
    cv.fill(vgrad('#050a22', '#1e3466', 0.0, 0.86))
    starfield(cv, mw(55, 160), 0.9, big=mw(2, 5))
    hill_layer(cv, [(XMIN - 0.1, 0.84), (0.1, 0.80), (0.3, 0.83), (0.7, 0.81), (0.9, 0.78), (XMAX + 0.1, 0.83)], '#2a2630')
    cv.over(vgrad('#2a2420', '#14100e', 0.86, 1.0), band(0.87, 1.1))
    # concrete pedestal and the steel alidade
    cv.shape(rect(0.40, 0.78, 0.66, 0.92), '#b8b4ac', bevel=0.014, gloss=0.2, shadow=0.4)
    al = union(poly([(0.38, 0.80), (0.68, 0.80), (0.62, 0.56), (0.44, 0.56)]))
    cv.shape(al, '#8e98a4', bevel=0.012, gloss=0.35, shadow=0.4)
    cv.mul(lines([((0.40, 0.79), (0.60, 0.58)), ((0.66, 0.79), (0.46, 0.58)), ((0.41, 0.70), (0.65, 0.70))], 0.012) * al, 0.4)
    cv.shape(ell(0.53, 0.56, 0.05), '#6a737e', bevel=0.014, gloss=0.5, shadow=0.3)
    bowl(cv, 0.50, 0.40, 0.37, k=0.60, ang=33, axis=(0.45, 0.55), col='#f4f6f8', back='#8e98a6', lw=0.014)
    cv.add('#ff4a3a', ell(0.88, 0.76, 0.008, soft=1.0))
    cv.glow(ell(0.88, 0.76, 0.006), '#ff4a3a', 0.01, 0.6)
    return fin(cv, 'steel')


def hz_bundle_relay_station():
    cv = Canvas(70126)
    cv.fill(vgrad('#030308', '#0a0a1a'))
    starfield(cv, 45, 0.85, big=2)
    cv.add('#4a3a8a', np.clip((noise(cv.rng, 3, 3) - 0.5) * 2, 0, 1) * 0.25)
    # the distant Earth, a blue dot
    glowdot(cv, 0.15, 0.17, 0.016, '#6fb4ff', g=3.5, strength=1.0)
    # solar wings
    for (a, b) in ((0.05, 0.36), (0.64, 0.95)):
        pm = rect(a, 0.50, b, 0.60)
        cv.shape(pm, '#22386a', bevel=0.006, gloss=0.6, shadow=0.3)
        cv.over('#7a9ad8', lines([((x, 0.50), (x, 0.60)) for x in np.linspace(a, b, 6)[1:-1]] + [((a, 0.55), (b, 0.55))], 0.004) * pm * 0.6)
    cv.shape(rect(0.30, 0.545, 0.70, 0.555), '#9aa4b0', bevel=0.003, shadow=0.2)
    # the bus, in gold foil
    bus = rect(0.38, 0.42, 0.62, 0.68)
    foil = np.clip(full3('#d8a83a') * (0.75 + 0.5 * noise(cv.rng, 40, 2)[..., None]), 0, 1)
    cv.shape(bus, foil, bevel=0.016, gloss=0.6, shadow=0.35, grad=0.1)
    cv.over('#8a6020', lines([((0.40, 0.44), (0.46, 0.66)), ((0.52, 0.43), (0.60, 0.62))], 0.004) * bus * 0.6)
    cv.shape(rect(0.40, 0.62, 0.48, 0.66), '#2a2a30', bevel=0.004, shadow=0, gloss=0.3)
    # the laser terminal
    P = T(0.585, 0.42, 40)
    lt = poly([P(0, -0.025), P(0.10, -0.025), P(0.10, 0.025), P(0, 0.025)])
    cv.shape(lt, '#e8eaec', bevel=0.012, gloss=0.6, shadow=0.25)
    cv.shape(ell(*P(0.10, 0), 0.02), '#1a2a3a', bevel=0.006, gloss=0.8, shadow=0)
    cv.add('#7affb0', line([P(0.11, 0), P(0.60, 0)], 0.004, soft=1.2) * 0.6)
    cv.glow(ell(*P(0.10, 0), 0.008), '#7affb0', 0.012, 0.8)
    # big dish toward the blue dot, small dish the other way
    cv.shape(line([(0.42, 0.44), (0.33, 0.36)], 0.016), '#9aa4b0', bevel=0.004, shadow=0.2)
    bowl(cv, 0.31, 0.32, 0.16, k=0.55, ang=45, axis=(0.55, 0.55), col='#f2f4f6', back='#8a929e', lw=0.011)
    cv.shape(line([(0.58, 0.66), (0.67, 0.74)], 0.014), '#9aa4b0', bevel=0.004, shadow=0.2)
    bowl(cv, 0.69, 0.77, 0.10, k=0.5, ang=45, axis=(-0.5, -0.55), col='#eef0f2', back='#808894', lw=0.01)
    dm = Z()
    for i in range(1, 6):
        t = i / 6.0
        dm = union(dm, ell(0.24 + (0.15 - 0.24) * t, 0.25 + (0.17 - 0.25) * t, 0.007))
    cv.add('#bfe0ff', dm * 0.8)
    return fin(cv, 'violet')


# ============================================================== wonders
def _sinai_massif(cv, y0, dy=0.0):
    pts = [(XMIN - 0.1, 0.36), (-0.12, 0.26), (0.0, 0.30), (0.10, 0.17), (0.22, 0.24), (0.33, 0.07),
           (0.45, 0.17), (0.56, 0.11), (0.68, 0.24), (0.80, 0.15), (0.92, 0.27), (1.04, 0.20), (1.16, 0.32),
           (XMAX + 0.1, 0.28)]
    pts = [(XMIN - 0.1, y0)] + [(x, y + dy) for (x, y) in pts] + [(XMAX + 0.1, y0)]
    m = poly(pts, soft=1.2)
    n = noise(cv.rng, 7, 4)
    col = vgrad('#cf6a44', '#8a3a26', 0.07 + dy, y0) * (0.8 + 0.4 * n[..., None])
    cv.shape(m, np.clip(col, 0, 1), bevel=0.03, gloss=0.05, shadow=0.0, outline=0.35, grad=0)
    # shadowed gullies and faces
    sh = Z()
    for (x, y) in pts[2:-2]:
        sh = union(sh, poly([(x, y + 0.01), (x + 0.10, y0), (x + 0.03, y0)]))
    cv.mul(blur(sh, 0.006) * m, 0.30)
    cv.add('#ffc89a', np.clip(m - shift(m, 0.01, 0.012), 0, 1) * 0.35)
    return m


def _monastery(cv, x0, x1, top, base, s=1.0):
    """St Catherine's: the walls of granite blocks with buttress towers, the bell tower and basilica roof inside."""
    granite = '#cdb895'
    # basilica roof and bell tower behind the wall
    cv.shape(poly([(0.26, top + 0.02), (0.30, top - 0.05 * s), (0.52, top - 0.05 * s), (0.56, top + 0.02)]), '#7a7a80', bevel=0.01, gloss=0.3, shadow=0.3)
    bt = (0.60, 0.065 * s)
    tb = top - 0.25 * s
    cv.shape(rect(bt[0] - bt[1] / 2, tb, bt[0] + bt[1] / 2, top + 0.02), tex(cv, '#e2d4b4', 30, 0.15), bevel=0.012, gloss=0.2, shadow=0.35)
    for k in range(2):
        y = tb + 0.03 * s + k * 0.075 * s
        cv.shape(union(rect(bt[0] - 0.014 * s, y + 0.012 * s, bt[0] + 0.014 * s, y + 0.045 * s), ell(bt[0], y + 0.012 * s, 0.014 * s)), '#2a2430', bevel=0.003, shadow=0, gloss=0)
    cv.shape(poly([(bt[0] - bt[1] * 0.62, tb + 0.004), (bt[0], tb - 0.07 * s), (bt[0] + bt[1] * 0.62, tb + 0.004)]), '#6a6a72', bevel=0.008, gloss=0.3, shadow=0.25)
    # cypresses
    for (x, h) in ((0.70, 0.12), (0.75, 0.09), (0.20, 0.10)):
        cv.shape(ell(x, top - h * 0.3 * s, 0.018 * s, h * 0.6 * s), '#2e4a2a', bevel=0.01, gloss=0.1, shadow=0.25)
    wm = rect(x0, top, x1, base)
    cv.shape(wm, tex(cv, granite, 22, 0.22), bevel=0.012, gloss=0.15, shadow=0.4)
    crs = lines([((x0, y), (x1, y)) for y in np.arange(top + 0.03, base, 0.035 * s)], 0.004)
    cv.mul(crs * wm, 0.18)
    for x in (x0, 0.36, 0.64, x1):
        bm = rect(x - 0.04 * s, top - 0.035 * s, x + 0.04 * s, base)
        cv.shape(bm, tex(cv, lighten(granite, 0.06), 22, 0.2), bevel=0.012, gloss=0.2, shadow=0.35)
        cv.mul(lines([((x - 0.04 * s, y), (x + 0.04 * s, y)) for y in np.arange(top, base, 0.035 * s)], 0.004) * bm, 0.18)
    cv.mul(rects([(x - 0.008, top + 0.06 * s, x + 0.008, top + 0.10 * s) for x in (0.20, 0.30, 0.50, 0.75, 0.82)]), 0.75)
    cv.shape(union(rect(0.47, base - 0.10 * s, 0.53, base), ell(0.50, base - 0.10 * s, 0.03)), '#3a2a20', bevel=0.004, shadow=0, gloss=0)


def hz_st_catherines_library():
    cv = Canvas(70114)
    if ICON:
        cv.fill(vgrad('#163c8a', '#6a9ad2', 0.0, 0.62))
        _sinai_massif(cv, 0.70)
        cv.over(vgrad('#e2c08a', '#b8935a', 0.80, 1.0), band(0.80, 1.1))
        _monastery(cv, 0.10, 0.90, 0.56, 0.86)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the library inside the monastery, the mountain through its window
    cv.fill(vgrad('#2f62b4', '#f2dcb8', 0.10, 0.50))
    cv.add('#fff4dc', ell(0.40, 0.30, 0.2, 0.12, soft=30) * 0.3)
    _sinai_massif(cv, 0.72, dy=0.12)
    _monastery(cv, -0.2, 1.2, 0.545, 0.80, s=0.7)
    win = union(rect(0.33, 0.30, 0.67, 0.64), ell(0.50, 0.30, 0.17, 0.17))
    outside = cv.img.copy()
    # interior
    wall = tex(cv, '#a6865e', 10, 0.18) * vgrad('#7a7a7a', '#ffffff', 0.0, 0.7)
    cv.fill(np.clip(wall, 0, 1))
    # vault ribs
    for (r, w) in ((0.72, 0.05), (0.98, 0.06)):
        cv.shape(arc(0.5, 0.86, r * 1.35, r, 180, 360, w), tex(cv, '#9a7a54', 20, 0.2), bevel=0.02, gloss=0.15, shadow=0.4)
    cv.mul(np.clip(1 - YN / 0.35, 0, 1) * 0.55, 1.0)
    # the window reveal and the view
    rev = union(rect(0.30, 0.30, 0.70, 0.67), ell(0.50, 0.30, 0.20, 0.20))
    cv.shape(rev, tex(cv, '#c8a878', 20, 0.15), bevel=0.03, depth=-1.0, gloss=0.1, shadow=0, outline=0.5)
    cv.img = cv.img * (1 - win[..., None]) + outside * win[..., None]
    cv.shape(sub(rev, win), tex(cv, '#d8b888', 20, 0.15), bevel=0.012, gloss=0.2, shadow=0, outline=0.3)
    cv.add('#fff0d0', blur(poly([(0.36, 0.62), (0.64, 0.62), (0.80, 1.0), (0.24, 1.0)]), 0.03) * 0.18)
    # floor
    fl = band(0.80, 1.1)
    cv.over(tex(cv, '#8a6e50', 12, 0.2) * vgrad('#ffffff', '#6a6a6a', 0.8, 1.0), fl)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.84, 0.90, 0.97)] + [((0.5 + k * 0.08, 0.80), (0.5 + k * 0.2, 1.0)) for k in range(-12, 13)], 0.004) * fl, 0.3)
    cv.add('#fff0d0', ell(0.5, 0.90, 0.22, 0.06, soft=20) * 0.35)
    # bookcases of codices on both sides
    rng = np.random.default_rng(70114)
    codices(cv, XMIN - 0.02, 0.26, 0.14, 0.82, 5, rng)
    codices(cv, 0.74, XMAX + 0.02, 0.14, 0.82, 5, rng)
    # the lectern and the great Bible
    cv.shape(poly([(0.54, 0.86), (0.62, 0.86), (0.60, 0.66), (0.56, 0.66)]), grain_field(cv, '#5a3a22', 160, vertical=True), bevel=0.01, gloss=0.25, shadow=0.45)
    cv.shape(rect(0.50, 0.85, 0.66, 0.88), '#4a2e1a', bevel=0.006, shadow=0.3)
    cv.shape(poly([(0.45, 0.64), (0.70, 0.60), (0.72, 0.66), (0.47, 0.70)]), '#4a2a18', bevel=0.008, gloss=0.3, shadow=0.4)
    cv.shape(poly([(0.465, 0.625), (0.58, 0.60), (0.585, 0.655), (0.475, 0.68)]), '#f2e4c0', bevel=0.006, gloss=0.15, shadow=0.2)
    cv.shape(poly([(0.585, 0.60), (0.70, 0.585), (0.705, 0.637), (0.585, 0.655)]), '#f0e0b8', bevel=0.006, gloss=0.15, shadow=0.2)
    cv.mul(lines([((0.48 + 0.003 * k, 0.635 + 0.01 * k), (0.57, 0.612 + 0.01 * k)) for k in range(4)] +
                  [((0.60, 0.605 + 0.01 * k), (0.69, 0.592 + 0.01 * k)) for k in range(4)], 0.004), 0.25)
    page = spoly([(0.585, 0.60), (0.56, 0.55), (0.50, 0.53), (0.47, 0.56), (0.52, 0.59)], 4)
    cv.shape(page, '#f6ead0', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5)
    # the monk turning the page
    sk = '#d4a07a'
    robe = [(-0.16, 0.0), (0.18, 0.0), (0.13, 0.5), (-0.13, 0.5)]
    b, hc, hr = man(cv, 0.38, 0.95, 0.62, 1, '#16161a', skin=sk, legc='#16161a',
                    arms=([(0.10, 0.62), (0.19, 0.50)], [(0.14, 0.66), (0.20, 0.72)]), legs=(None, None),
                    robe=robe, expr='serene', hair='long', hairc='#6a6460', beard='long', beardc='#8a8480', look=(1, 1))
    hx, hy = hc
    cv.shape(union(rect(hx - hr * 1.05, hy - hr * 1.75, hx + hr * 1.05, hy - hr * 0.55), ell(hx, hy - hr * 1.75, hr * 1.05, hr * 0.22)), '#121216',
             bevel=0.006, gloss=0.3, shadow=0, outline=0.5)
    cv.add('#fff0d0', np.clip(b['mask'] - shift(b['mask'], 0.006, 0.0), 0, 1) * 0.35)
    return fin(cv, 'gold', 'gold')


def _haeinsa_hall(cv, lamp=(0.0, -0.06, 2.6)):
    """One-point perspective of a Janggyeong Panjeon depository hall: racks of carved blocks on both sides, plaster
    and slatted windows above them, a beamed ceiling, an earth floor and a doorway to the pine hills at the far end."""
    vx, vy, f = 0.50, 0.42, 0.42
    A, FL, CE, RT, ZM = 0.5, 0.42, -0.66, -0.22, 9.0
    dx, dy = XN - vx, YN - vy
    e = 1e-4
    zw = f * A / np.maximum(np.abs(dx), e)
    zf = np.where(dy > e, f * FL / np.maximum(dy, e), 1e9)
    zc = np.where(dy < -e, f * (-CE) / np.maximum(-dy, e), 1e9)
    z = np.minimum(np.minimum(zw, zf), zc)
    endw = z > ZM
    z = np.minimum(z, ZM)
    Xw, Yw = dx * z / f, dy * z / f
    isw = (zw <= zf) & (zw <= zc) & ~endw
    isf = (zf < zw) & (zf <= zc) & ~endw
    isc = ~isw & ~isf & ~endw
    side = np.where(dx < 0, 0, 1)
    col = np.zeros((H, W, 3), np.float32)
    far = np.clip((z - 2.5) / 4.0, 0, 1)
    # racks
    rk = isw & (Yw >= RT)
    rowh = 0.16
    rv = (Yw - RT) / rowh
    row = np.floor(rv)
    v = rv - row
    bw_ = mw(0.10, 0.032)
    bi = np.floor(z / bw_)
    fr = z / bw_ - bi
    shade = 0.5 + 0.5 * h01(bi * 1.7 + row * 31.0 + side * 997.0)
    shade = shade * (1 - far) + 0.75 * far
    blockc = C('#4e321c') * shade[..., None]
    gap = (fr < 0.2) * (1 - far)
    blockc = blockc * (1 - 0.8 * gap[..., None])
    edge = ((fr > 0.2) & (fr < 0.38)) * (1 - far)
    blockc = blockc * (1 + 0.6 * edge[..., None])
    # each block has a lighter end-cleat at its top and bottom
    cle = (((v > 0.24) & (v < 0.32)) | (v > 0.92)) * (1 - far)
    blockc = blockc * (1 + 0.45 * cle[..., None])
    boardc = C('#9a6c40') * (0.9 + 0.1 * h01(row)[..., None])
    darkc = C('#140c08')
    isboard = v < 0.13
    isgapc = (v >= 0.13) & (v < 0.24)
    rc = np.where(isboard[..., None], boardc, np.where(isgapc[..., None], darkc, blockc))
    post = (np.abs(z / 1.4 - np.round(z / 1.4)) < 0.035 / np.maximum(1.0, z * 0.25)) & (z > 0.6)
    rc = np.where(post[..., None], C('#6a4628'), rc)
    col = np.where(rk[..., None], rc, col)
    # upper walls: plaster, timber and slatted windows
    up = isw & (Yw < RT)
    pc = full3('#b0aa9c') * (0.9 + 0.1 * noise(cv.rng, 30, 2)[..., None])
    wz = (z / 2.2) % 1.0
    winm = (wz > 0.30) & (wz < 0.72) & (Yw > -0.56) & (Yw < -0.32)
    slat = ((z / 0.05) % 1.0) < 0.45
    daylight = C('#e6efd8')
    wc = np.where(slat[..., None], C('#5a4028'), daylight)
    wc = wc * (1 - far[..., None]) + C('#a8a890') * far[..., None]
    pc = np.where(winm[..., None], wc, pc)
    beam = (Yw > RT - 0.05) | (Yw < CE + 0.06)
    pc = np.where(beam[..., None], C('#4a3220'), pc)
    col = np.where(up[..., None], pc, col)
    # ceiling
    raf = ((z / 0.45) % 1.0) < 0.3
    cc = np.where(raf[..., None], C('#4a3422'), C('#2a1c12'))
    col = np.where(isc[..., None], cc, col)
    # floor
    fc = full3('#7a6248') * (0.85 + 0.3 * noise(cv.rng, 25, 3)[..., None])
    col = np.where(isf[..., None], fc, col)
    # far end wall with a doorway to the hills
    ec = full3('#a8a294')
    door = (np.abs(Xw) < 0.20) & (Yw > -0.24)
    sky_ = Yw < -0.02 + 0.04 * np.sin(Xw * 18.0)
    outc = np.where(sky_[..., None], C('#e8eee4'), C('#3e6a3e') * (0.8 + 0.4 * noise(cv.rng, 40, 2)[..., None]))
    ec = np.where(door[..., None], outc, ec)
    jamb = (np.abs(np.abs(Xw) - 0.20) < 0.025) & (Yw > -0.27) | ((np.abs(Yw + 0.255) < 0.025) & (np.abs(Xw) < 0.225))
    ec = np.where(jamb[..., None], C('#3a2818'), ec)
    col = np.where(endw[..., None], ec, col)
    # light: depth falloff, the lamp, daylight from the far door
    lx, ly, lz = lamp
    d2 = (Xw - lx) ** 2 + (Yw - ly) ** 2 + (z - lz) ** 2
    lampl = 2.0 / (1.0 + d2 * 2.0)
    amb = 0.30 + 0.55 / (1.0 + 0.25 * z)
    lit = col * (amb + lampl)[..., None] + C('#ff9a40') * (lampl * 0.18)[..., None]
    lit = np.where((endw & door)[..., None], col, lit)
    dd = np.clip(1 - np.sqrt((XN - vx) ** 2 + (YN - vy - 0.02) ** 2) / 0.25, 0, 1)
    cv.fill(np.clip(lit, 0, 1))
    cv.add('#d8e8c8', dd ** 2 * 0.25)
    cv.img = ndi.gaussian_filter(cv.img, (0.5 * U / 384.0, 0.5 * U / 384.0, 0))
    # the hanging lamp
    sx, sy = vx + f * lx / lz, vy + f * ly / lz
    cv.shape(line([(sx, vy + f * CE / lz), (sx, sy - 0.02)], mw(0.006, 0.002)), '#2a1c12', bevel=0, shadow=0, outline=0.2)
    cv.glow(ell(sx, sy, 0.04), '#ffb050', 0.08, 1.0)
    cv.shape(ellp(sx, sy, mw(0.03, 0.02), mw(0.04, 0.027)), '#ffd890', bevel=0.01, gloss=0.6, shadow=0, outline=0.4)
    cv.add('#fff4d0', ell(sx, sy, mw(0.015, 0.01)) * 0.8)
    return vx, vy, f


def hz_tripitaka_koreana():
    cv = Canvas(70116)
    _haeinsa_hall(cv)
    if not ICON:
        # the monk lifting one block to read it, in the lamplight at the right
        sk = '#d8a882'
        x, base, s = 0.86, 1.04, 0.72
        robe = [(-0.17, 0.0), (0.17, 0.0), (0.13, 0.5), (-0.13, 0.5)]
        b, hc, hr = man(cv, x, base, s, -1, '#7e7e78', skin=sk, legc='#5a5a56',
                        arms=([(0.14, 0.60), (0.24, 0.73)], [(0.18, 0.58), (0.27, 0.70)]), legs=(None, None), robe=robe,
                        expr='calm', hair=None, look=(1, -0.6))
        cv.shape(ell(hc[0] - 0.01, hc[1] - hr * 0.2, hr * 1.02, hr * 1.04) * (YN < hc[1] - hr * 0.3), '#c8987a', bevel=0.006, gloss=0.5, shadow=0, outline=0)
        P = T(x - 0.25 * s, base - 0.76 * s, 8)
        blk = poly([P(-0.07, -0.13), P(0.07, -0.13), P(0.07, 0.13), P(-0.07, 0.13)])
        cv.shape(blk, grain_field(cv, '#3e2818', 200, vertical=True, k=0.3), bevel=0.01, gloss=0.4, shadow=0.45, outline=0.6)
        segs = []
        for c in range(3):
            for r in range(5):
                segs += [(P(u0[0], u0[1]), P(u1[0], u1[1])) for (u0, u1) in [((-0.05 + c * 0.045, -0.10 + r * 0.05), (-0.03 + c * 0.045, -0.10 + r * 0.05)),
                                                                            ((-0.04 + c * 0.045, -0.115 + r * 0.05), (-0.04 + c * 0.045, -0.085 + r * 0.05))]]
        cv.mul(lines(segs, 0.004) * blk, 0.5)
        for hx_, hy_ in [h for h in b['hands'] if h is not None]:
            cv.shape(ell(hx_, hy_, s * 0.032), sk, bevel=0.006, gloss=0.3, shadow=0.2, outline=0.45)
        cv.add('#ffb060', np.clip(b['mask'] - shift(b['mask'], 0.008, 0.004), 0, 1) * 0.4)
    return fin(cv, 'gold', 'gold')


def _uruk_backdrop(cv, horizon=0.62):
    cv.fill(vgrad('#2e2452', '#f39a54', 0.0, horizon))
    cv.add('#ffd890', ell(0.86, horizon - 0.04, 0.10, soft=8.0) * 0.9)
    cv.add('#ffb070', ell(0.86, horizon - 0.04, 0.5, 0.3, soft=40.0) * 0.45)
    # the high terrace with the white temple, backlit
    ter = poly([(XMIN - 0.1, horizon), (-0.05, horizon), (0.05, 0.34), (0.62, 0.34), (0.74, horizon), (XMAX + 0.1, horizon)])
    cv.shape(ter, vgrad('#8a5a44', '#5a3428', 0.34, horizon), bevel=0.012, gloss=0.1, shadow=0, outline=0.45, grad=0)
    cv.mul(rects([(x, 0.36, x + 0.018, horizon) for x in np.arange(0.07, 0.62, 0.05)]) * ter, 0.22)
    tem = rect(0.14, 0.24, 0.50, 0.345)
    cv.shape(tem, vgrad('#f4e8d8', '#c8b098', 0.24, 0.345), bevel=0.01, gloss=0.2, shadow=0.3)
    cv.mul(rects([(x, 0.26, x + 0.012, 0.345) for x in np.arange(0.16, 0.50, 0.04)]) * tem, 0.2)
    cv.shape(rect(0.29, 0.29, 0.35, 0.345), '#3a2420', bevel=0.004, shadow=0, gloss=0)
    if WIDE:
        for (x, w, h) in ((0.80, 0.14, 0.05), (0.98, 0.12, 0.07), (1.12, 0.14, 0.04), (-0.18, 0.12, 0.05)):
            cv.shape(rect(x - w / 2, horizon - h, x + w / 2, horizon + 0.01), '#6a4232', bevel=0.006, gloss=0.1, shadow=0)


def hz_eanna_archive():
    cv = Canvas(70117)
    if ICON:
        _uruk_backdrop(cv, horizon=0.64)
        cv.over(vgrad('#6a3e2a', '#3a2016', 0.64, 1.0), band(0.64, 1.1))
        cx, cy, ang = 0.53, 0.56, -6
        P = T(cx, cy, ang)
        tab = rot(rrect(cx - 0.29, cy - 0.27, cx + 0.29, cy + 0.27, 0.09), ang, cx, cy)
        cv.mul(blur(shift(tab, 0.03, 0.04), 0.03), 0.5)
        cv.shape(tab, tex(cv, '#c27a4e', 30, 0.2), bevel=0.07, depth=1.1, gloss=0.25, shadow=0)
        sg, holes = tablet_marks(cx, cy - 0.02, 0.62, ang)
        cv.shape(sg * tab, '#8a4a2a', bevel=0.005, depth=-1.4, gloss=0, shadow=0, outline=0.3, ow=0.004)
        cv.shape(holes * tab, '#8a4a2a', bevel=0.012, depth=-1.4, gloss=0, shadow=0, outline=0.3, ow=0.004)
        # the cylinder seal lying across the tablet's foot
        Q = T(0.60, 0.80, 18)
        sm = poly([Q(-0.25, -0.055), Q(0.25, -0.055), Q(0.25, 0.055), Q(-0.25, 0.055)])
        cv.mul(blur(shift(sm, 0.02, 0.03), 0.02), 0.5)
        cv.shape(sm, tex(cv, '#4e5258', 30, 0.2), bevel=0.05, gloss=0.5, shadow=0, outline=0.6)
        cv.mul(lines([(Q(u, -0.045), Q(u + 0.02, 0.045)) for u in np.arange(-0.2, 0.2, 0.05)], 0.008) * sm, 0.35)
        cv.shape(ellp(*Q(0.25, 0), 0.02, 0.056, -18), '#6a6e74', bevel=0.008, gloss=0.4, shadow=0, outline=0.5)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the temple terraces at sunset; under the cone-mosaic portico the scribes and the official
    _uruk_backdrop(cv, horizon=0.60)
    fl = band(0.66, 1.1)
    cv.over(tex(cv, '#a07048', 20, 0.18) * vgrad('#ffffff', '#7a7a7a', 0.66, 1.0), fl)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.72, 0.80, 0.90)], 0.004) * fl, 0.25)
    cv.over(vgrad('#5a3426', '#3a2018', 0.60, 0.67), band(0.60, 0.67))
    cv.add('#ffb070', fl * np.clip(1 - (YN - 0.66) / 0.3, 0, 1) * 0.15)
    rng = cv.rng
    # portico beam and columns
    cv.shape(band(-0.1, 0.06), tex(cv, '#7a4a32', 20, 0.2), bevel=0.012, gloss=0.15, shadow=0.45)
    for (x0, x1) in ((-0.20, -0.06), (-0.01, 0.09), (0.91, 1.01), (1.06, 1.20)):
        cone_column(cv, x0, x1, 0.06, 0.70, rng)
    # jars along the right
    for (x, h) in ((0.70, 0.20), (0.80, 0.24), (0.93, 0.22)):
        base = 0.86
        jm = union(ell(x, base - h * 0.45, h * 0.28, h * 0.4), rect(x - h * 0.09, base - h * 0.95, x + h * 0.09, base - h * 0.6))
        cv.shape(jm, tex(cv, '#c8885a', 30, 0.15), bevel=h * 0.18, gloss=0.3, shadow=0.45)
        cv.shape(ell(x, base - h * 0.95, h * 0.13, h * 0.05), '#8a8a66', bevel=0.006, gloss=0.3, shadow=0, outline=0.5)
    # the official rolling his seal across the stopper of the big jar
    jx, jb, jh = 0.62, 0.92, 0.26
    jm = union(ell(jx, jb - jh * 0.45, jh * 0.3, jh * 0.42), rect(jx - jh * 0.1, jb - jh * 0.95, jx + jh * 0.1, jb - jh * 0.6))
    cv.shape(jm, tex(cv, '#c27c50', 30, 0.15), bevel=jh * 0.18, gloss=0.3, shadow=0.45)
    cv.shape(ell(jx, jb - jh * 0.97, jh * 0.17, jh * 0.07), '#9a9a72', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.5)
    sk = '#c08458'
    robe = [(-0.16, 0.0), (0.17, 0.0), (0.12, 0.44), (-0.12, 0.44)]
    b, hc, hr = man(cv, 0.47, 0.95, 0.50, 1, '#e8dcc0', skin=sk, legc=sk, sleeve=0.0,
                    arms=([(0.18, 0.56), (0.29, 0.555)], [(0.20, 0.60), (0.31, 0.585)]), legs=(None, None), robe=robe,
                    expr='calm', hair='short', hairc='#1a1210', beard='full', beardc='#1a1210', hat='headband', hatc='#e8dcc0')
    cv.mul(lines([((0.47 + d * 0.05, 0.75), (0.47 + d * 0.05 + 0.02, 0.95)) for d in range(-3, 4)], 0.004) * b['mask'] * (YN > 0.73), 0.25)
    cv.shape(rrect(0.605, 0.645, 0.655, 0.665, 0.008), '#4e5258', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.5)
    # two scribes seated with their tablets and reeds
    for (x, d, hair) in ((0.12, 1, 'bald'), (0.30, 1, 'short')):
        base = 0.93
        s = 0.42
        A = ([(x + d * s * 0.12, base - s * 0.30), (x + d * s * 0.24, base - s * 0.30)],
             [(x + d * s * 0.16, base - s * 0.40), (x + d * s * 0.27, base - s * 0.37)])
        sitting(cv, x, base, s, d, '#ece0c4', sk, arms=A, legc=sk, expr='calm', hair=hair, hairc='#2a1a12', look=(1, 1))
        tx, ty = x + d * s * 0.27, base - s * 0.30
        cv.shape(rrect(tx - 0.035, ty - 0.022, tx + 0.035, ty + 0.012, 0.01), '#b8784c', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5)
        cv.shape(line([(tx - 0.005, ty - 0.08), (tx + 0.02, ty - 0.02)], 0.006), '#d8c890', bevel=0, shadow=0.2, outline=0.4, ow=0.003)
    # baskets of finished tablets
    for x in (0.40, -0.12, 1.10):
        cv.shape(ell(x, 0.90, 0.07, 0.04), '#a8844a', bevel=0.01, gloss=0.2, shadow=0.4)
        cv.shape(ells([(x - 0.03 + k * 0.03, 0.87 - (k % 2) * 0.01, 0.022, 0.016) for k in range(3)]), '#b8764a', bevel=0.006, gloss=0.2, shadow=0.2)
    return fin(cv, 'gold', 'gold')


def _chappe_icon(cv):
    cv.fill(vgrad('#6f9ed8', '#e2eef6', 0.0, 0.66))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.5 * np.clip(1.1 - YN / 0.6, 0, 1))
    hz = '#d8e6f0'
    hill_layer(cv, [(XMIN - 0.1, 0.62), (0.1, 0.60), (0.22, 0.585), (0.36, 0.61), (XMAX + 0.1, 0.63)], '#7aa070', hz=0.6, hazec=hz)
    stone_house(cv, 0.22, 0.592, 0.08, hz=0.6, hazec=hz)
    mech(cv, 0.22, 0.512, 0.06, 135, 45, col=mix('#1b1714', hz, 0.5), th=0.008, slats=False)
    hill_layer(cv, [(XMIN - 0.1, 0.72), (0.2, 0.69), (0.40, 0.655), (0.6, 0.69), (XMAX + 0.1, 0.73)], '#5f9450', hz=0.35, hazec=hz)
    stone_house(cv, 0.40, 0.665, 0.17, hz=0.35, hazec=hz)
    mech(cv, 0.40, 0.495, 0.13, 135, 45, col=mix('#1b1714', hz, 0.25), th=0.014, slats=False)
    hill_layer(cv, [(XMIN - 0.1, 1.0), (0.4, 0.92), (0.62, 0.84), (0.72, 0.825), (0.85, 0.84), (XMAX + 0.1, 0.88)], '#4a8a3a')
    stone_house(cv, 0.66, 0.835, 0.58)
    mech(cv, 0.66, 0.255, 0.34, 135, 45, col='#1b1714', th=0.03)


def hz_chappe_telegraph_line():
    cv = Canvas(70119)
    if ICON:
        _chappe_icon(cv)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the line marching over the hills; the operators at the nearest station
    K.sky(cv, 'day', horizon=0.6, clouds=0.45)
    hz = '#d6e4ee'
    LA, RA = 135, 45
    hill_layer(cv, [(XMIN - 0.1, 0.58), (0.4, 0.57), (0.8, 0.55), (1.05, 0.53), (1.18, 0.545), (XMAX + 0.1, 0.56)], '#88a87a', hz=0.6, hazec=hz)
    for (x, b, s) in ((1.05, 0.533, 0.05), (1.20, 0.548, 0.035)):
        stone_house(cv, x, b, s, hz=0.6, hazec=hz)
        mech(cv, x, b - s * 0.98, s * 0.75, LA, RA, col=mix('#1b1714', hz, 0.5), th=0.004, slats=False)
    hill_layer(cv, [(XMIN - 0.1, 0.66), (0.3, 0.64), (0.55, 0.60), (0.78, 0.585), (1.0, 0.61), (XMAX + 0.1, 0.65)], '#6a9a5a', hz=0.35, hazec=hz)
    stone_house(cv, 0.78, 0.592, 0.11, hz=0.35, hazec=hz)
    mech(cv, 0.78, 0.592 - 0.108, 0.085, LA, RA, col=mix('#1b1714', hz, 0.3), th=0.007, slats=False)
    hill_layer(cv, [(XMIN - 0.1, 0.70), (0.0, 0.68), (0.25, 0.70), (0.6, 0.74), (XMAX + 0.1, 0.76)], '#5a8e48', hz=0.15, hazec=hz)
    # the near station on its knoll
    hill_layer(cv, [(XMIN - 0.1, 0.80), (-0.05, 0.76), (0.15, 0.74), (0.35, 0.78), (0.6, 0.88), (XMAX + 0.1, 0.92)], '#4a8238')
    stone_house(cv, 0.14, 0.77, 0.66, wf=0.36, hf=0.44)
    mech(cv, 0.14, 0.12, 0.42, LA, RA, col='#1b1714', th=0.022)
    # foreground bank
    hill_layer(cv, [(XMIN - 0.1, 0.90), (0.3, 0.89), (0.7, 0.91), (XMAX + 0.1, 0.90)], '#3e7a30')
    # the second operator at the manipulator: a small copy of the semaphore on a post, its handles worked by hand
    px = -0.10
    cv.shape(rect(px - 0.014, 0.64, px + 0.014, 0.99), '#4a3626', bevel=0.006, gloss=0.25, shadow=0.35)
    mech(cv, px, 0.635, 0.26, LA, RA, col='#2a221c', th=0.02, hub='#c8a050', slats=False)
    # hedgerow trees on the hills
    for (x, y, r) in ((0.55, 0.735, 0.03), (0.60, 0.74, 0.024), (0.92, 0.75, 0.035), (0.97, 0.755, 0.028), (1.18, 0.77, 0.03),
                      (0.30, 0.69, 0.02), (0.66, 0.60, 0.014), (0.70, 0.602, 0.012)):
        cv.shape(rect(x - r * 0.12, y - r * 0.3, x + r * 0.12, y + r * 0.6), '#4a3626', bevel=0.002, shadow=0.1, outline=0.3)
        cv.shape(ells([(x, y - r, r, r * 0.9), (x - r * 0.6, y - r * 0.6, r * 0.7, r * 0.6), (x + r * 0.6, y - r * 0.6, r * 0.7, r * 0.6)]),
                 '#3a6a2a', bevel=r * 0.4, gloss=0.1, shadow=0.25, outline=0.4)
    sk = '#e0aa82'
    man(cv, 0.02, 0.99, 0.40, -1, '#8a5a32', skin=sk, legc='#d8d0bc', shoe='#2a1e18',
        arms=([(0.18, 0.80), (0.29, 0.86)], [(0.14, 0.70), (0.29, 0.84)]), expr='calm', hair='short', hairc='#3a2618',
        hat='headband', hatc='#b8302a', look=(1, -0.5))
    # the first operator with the brass telescope
    b, hc, hr = man(cv, 0.40, 0.99, 0.44, 1, '#2a3a7a', skin=sk, legc='#e6e0d0', shoe='#1e1814',
                    arms=([(0.10, 0.70), (0.13, 0.84)], [(0.12, 0.66), (0.22, 0.80)]), expr='calm', hair='short', hairc='#4a3020', look=(1, -0.3))
    hx, hy = hc
    bic = union(ellp(hx - 0.005, hy - hr * 0.85, hr * 1.9, hr * 0.62, 0), poly([(hx - hr * 1.9, hy - hr * 0.8), (hx, hy - hr * 2.0), (hx + hr * 1.9, hy - hr * 0.8)]))
    cv.shape(bic, '#16161c', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
    ck = (hx + hr * 0.6, hy - hr * 1.15)
    for (r, c) in ((hr * 0.42, '#c8302a'), (hr * 0.29, '#f4f2ec'), (hr * 0.16, '#2a4ab0')):
        cv.shape(ell(ck[0], ck[1], r), c, bevel=0.003, gloss=0.3, shadow=0, outline=0.3, ow=0.003)
    Q = T(hx + hr * 0.6, hy - hr * 0.1, 11)
    tel = union(poly([Q(0, -0.012), Q(0.12, -0.016), Q(0.12, 0.016), Q(0, 0.012)]), poly([Q(0.12, -0.02), Q(0.24, -0.023), Q(0.24, 0.023), Q(0.12, 0.02)]))
    cv.shape(tel, '#d8a840', bevel=0.012, gloss=0.8, shadow=0.35, outline=0.55)
    for hnd in b['hands']:
        if hnd is not None:
            cv.shape(ell(hnd[0], hnd[1], 0.014), sk, bevel=0.004, gloss=0.3, shadow=0.2, outline=0.4)
    return fin(cv, 'gold', 'gold')


def _livery_front(cv):
    cv.fill(vgrad('#14204a', '#3e5a92', 0.0, 0.9))
    stone = '#ece6d8'
    x0, x1, top, base = 0.07, 0.93, 0.22, 0.92
    fac = rect(x0, top, x1, base)
    cv.shape(fac, tex(cv, stone, 18, 0.12), bevel=0.012, gloss=0.2, shadow=0.4)
    cv.mul(lines([((x0, y), (x1, y)) for y in np.arange(top + 0.05, base, 0.05)], 0.003) * fac, 0.12)
    cv.shape(rect(x0 - 0.02, top - 0.04, x1 + 0.02, top + 0.012), lighten(stone, 0.1), bevel=0.01, gloss=0.3, shadow=0.35)
    cv.shape(rect(x0 - 0.01, top - 0.075, x1 + 0.01, top - 0.035), stone, bevel=0.008, gloss=0.2, shadow=0.25)
    cv.shape(rect(x0 - 0.02, base - 0.03, x1 + 0.02, base + 0.01), darken(stone, 0.06), bevel=0.008, shadow=0.2)
    for x in (0.17, 0.33, 0.67, 0.83):
        wm = union(rect(x - 0.05, 0.42, x + 0.05, 0.80), ell(x, 0.42, 0.05))
        cv.shape(union(rect(x - 0.062, 0.415, x + 0.062, 0.81), ell(x, 0.415, 0.062)), lighten(stone, 0.06), bevel=0.008, gloss=0.2, shadow=0.25)
        cv.shape(wm, vgrad('#2a3a62', '#141c34', 0.36, 0.8), bevel=0.006, depth=-1, gloss=0.2, shadow=0, outline=0.5)
        cv.add('#ffd890', wm * 0.18)
        cv.mul(union(rect(x - 0.004, 0.37, x + 0.004, 0.80), rect(x - 0.05, 0.58, x + 0.05, 0.588)) * wm, 0.0)
        cv.over('#e8e2d4', union(rect(x - 0.004, 0.37, x + 0.004, 0.80), rect(x - 0.05, 0.58, x + 0.05, 0.588)) * wm)
    for x in (0.25, 0.75, 0.41, 0.59):
        cv.shape(rect(x - 0.016, 0.30, x + 0.016, 0.89), lighten(stone, 0.08), bevel=0.01, gloss=0.3, shadow=0.3)
    # the door and the carved arms above it
    cv.shape(union(rect(0.44, 0.66, 0.56, 0.90), ell(0.50, 0.66, 0.06)), '#1e2a4a', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.5)
    cv.mul(rect(0.497, 0.62, 0.503, 0.90), 0.5)
    gold = '#e2b84a'
    for sg in (-1, 1):
        sc = sline([(0.50 + sg * 0.05, 0.34), (0.50 + sg * 0.10, 0.38), (0.50 + sg * 0.09, 0.47), (0.50 + sg * 0.06, 0.52)], 0.02)
        cv.shape(sc, gold, bevel=0.008, gloss=0.6, shadow=0.3, outline=0.5)
    sh = spoly([(0.43, 0.32), (0.57, 0.32), (0.57, 0.44), (0.50, 0.53), (0.43, 0.44)], 4)
    cv.shape(sh, '#22408a', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
    chev = sub(poly([(0.43, 0.47), (0.50, 0.38), (0.57, 0.47), (0.57, 0.50), (0.50, 0.41), (0.43, 0.50)]), Z())
    cv.shape(chev * sh, gold, bevel=0.005, gloss=0.6, shadow=0.15, outline=0.3)
    cv.shape(ells([(0.465, 0.355, 0.014, 0.01), (0.535, 0.355, 0.014, 0.01), (0.50, 0.475, 0.014, 0.01)]), '#c03a30', bevel=0.004, gloss=0.5, shadow=0.1, outline=0.4)
    cv.shape(ell(0.50, 0.30, 0.03, 0.02), gold, bevel=0.008, gloss=0.6, shadow=0.25, outline=0.5)


def hz_stationers_hall():
    cv = Canvas(70121)
    if ICON:
        _livery_front(cv)
        return fin(cv, 'silver', 'silver')
    # ---- splash: the panelled hall; the clerk enters a new book in the register
    cv.fill(tex(cv, '#e6dcc4', 12, 0.12) * vgrad('#9a9a9a', '#ffffff', 0.0, 0.45))
    for x in (-0.14, 0.12, 0.88, 1.14):
        wm = union(rect(x - 0.06, 0.12, x + 0.06, 0.44), ell(x, 0.12, 0.06))
        cv.shape(wm, vgrad('#cfe2f2', '#9ab8d4', 0.06, 0.44), bevel=0.008, depth=-1, gloss=0.3, shadow=0, outline=0.5)
        cv.over('#6a5a44', lines([((x, 0.06), (x, 0.44)), ((x - 0.06, 0.24), (x + 0.06, 0.24)), ((x - 0.06, 0.34), (x + 0.06, 0.34))], 0.004) * wm)
        cv.add('#fff4dc', wm * 0.25)
    # banners
    pal = [('#9a2a2a', '#e2b84a'), ('#1e3a7a', '#f2eee4'), ('#2a5a3a', '#e2b84a'), ('#6a2a6a', '#e2b84a'), ('#1e3a7a', '#e2b84a'), ('#9a2a2a', '#f2eee4')]
    for i, x in enumerate((-0.22, 0.02, 0.24, 0.76, 0.98, 1.20)):
        c1, c2 = pal[i]
        bm = poly([(x - 0.045, 0.04), (x + 0.045, 0.04), (x + 0.045, 0.27), (x, 0.31), (x - 0.045, 0.27)])
        cv.shape(bm, c1, bevel=0.008, gloss=0.2, shadow=0.35)
        cv.over(c2, poly([(x - 0.045, 0.16), (x, 0.11), (x + 0.045, 0.16), (x + 0.045, 0.19), (x, 0.14), (x - 0.045, 0.19)]) * bm)
        cv.shape(rect(x - 0.06, 0.035, x + 0.06, 0.045), '#5a3a20', bevel=0.003, shadow=0.2)
    # oak panelling
    pnl = band(0.44, 0.86)
    oak = grain_field(cv, '#7a4e2a', 200, vertical=True, k=0.22)
    cv.shape(pnl, oak, bevel=0.01, gloss=0.2, shadow=0.35)
    for x in np.arange(XMIN, XMAX, 0.11):
        for (a, b_) in ((0.47, 0.62), (0.65, 0.83)):
            cv.shape(rect(x + 0.012, a, x + 0.098, b_), oak, bevel=0.008, depth=-0.8, gloss=0.15, shadow=0, outline=0.3)
    # the carved screen at the back
    sx0, sx1, st, sb = 0.20, 0.80, 0.10, 0.86
    scr = rect(sx0, st, sx1, sb)
    cv.shape(scr, grain_field(cv, '#5a361c', 220, vertical=True, k=0.25), bevel=0.014, gloss=0.25, shadow=0.45)
    for x in (0.32, 0.50, 0.68):
        op = union(rect(x - 0.06, 0.40, x + 0.06, 0.86), ell(x, 0.40, 0.06))
        cv.shape(op, '#1e140c', bevel=0.012, depth=-1.2, gloss=0, shadow=0, outline=0.5)
        cv.shape(ring(x, 0.40, 0.066, 0.066, 0.012) * (YN < 0.40), '#7a5230', bevel=0.004, gloss=0.4, shadow=0.15, outline=0.35)
    cv.shape(rects([(x - 0.012, 0.20, x + 0.012, 0.86) for x in (0.23, 0.41, 0.59, 0.77)]), '#6a4426', bevel=0.008, gloss=0.4, shadow=0.3)
    cr_ = Z()
    for k in range(9):
        x = sx0 + 0.02 + k * (sx1 - sx0 - 0.04) / 8.0
        cr_ = union(cr_, ell(x, st - 0.01, 0.025, 0.035), poly([(x - 0.01, st - 0.03), (x, st - 0.08), (x + 0.01, st - 0.03)]))
    cv.shape(cr_, '#6a4426', bevel=0.01, gloss=0.4, shadow=0.35)
    cv.shape(rect(sx0 - 0.01, 0.18, sx1 + 0.01, 0.21), '#6a4426', bevel=0.008, gloss=0.4, shadow=0.3)
    # floor
    fl = band(0.86, 1.1)
    chk = ((np.floor(XN / 0.08 + YN * 3) + np.floor(YN / 0.04)) % 2)[..., None]
    cv.over(np.clip(full3('#d8d0c0') * (0.75 + 0.25 * chk), 0, 1), fl)
    # members standing round the table
    sk = '#e2ae8a'
    gowns = [(0.08, 1, '#1a1a22', 'bald', '#d8d2c8'), (0.24, 1, '#2a1e3a', 'short', '#6a5a4a'), (0.76, -1, '#1a1a22', 'short', '#3a2a1a'),
             (0.92, -1, '#2a1e1e', 'bald', '#a8a49c'), (-0.12, 1, '#1e2230', 'short', '#2a1e14'), (1.12, -1, '#1a1a22', 'short', '#8a6a4a')]
    for (x, d, c, hair, hc_) in gowns:
        robe = [(-0.17, 0.0), (0.17, 0.0), (0.15, 0.52), (-0.15, 0.52)]
        b, hc, hr = man(cv, x, 0.995, 0.50, d, c, skin=sk, legc=c, arms=([(0.06, 0.56), (0.12, 0.44)], [(0.10, 0.58), (0.20, 0.50)]),
                        legs=(None, None), robe=robe, expr='calm', hair=hair, hairc=hc_, look=(1, 0.5))
        fur = ellp(hc[0] - d * 0.006, hc[1] + hr * 1.45, hr * 1.55, hr * 0.38, 0) * (1 - ell(hc[0], hc[1] + hr * 1.2, hr * 0.5, hr * 0.4))
        cv.shape(fur, '#6a4e36', bevel=0.006, gloss=0.15, shadow=0.15, outline=0.4)
    # the table, the register, the clerk
    b, hc, hr = man(cv, 0.50, 0.88, 0.40, 1, '#1a1a22', skin=sk, legc='#1a1a22', arms=([(0.06, 0.40), (0.14, 0.34)], [(0.12, 0.42), (0.22, 0.38)]),
                    legs=(None, None), expr='calm', hair='short', hairc='#4a3020', look=(1, 1))
    cv.shape(rect(0.30, 0.74, 0.70, 0.98), '#7a2a24', bevel=0.012, gloss=0.25, shadow=0.45)
    cv.shape(rect(0.29, 0.72, 0.71, 0.76), '#8a3a2e', bevel=0.008, gloss=0.3, shadow=0.3)
    reg = poly([(0.40, 0.725), (0.60, 0.725), (0.63, 0.755), (0.37, 0.755)])
    cv.shape(poly([(0.385, 0.728), (0.615, 0.728), (0.645, 0.762), (0.355, 0.762)]), '#4a2a18', bevel=0.004, gloss=0.3, shadow=0.35)
    cv.shape(reg, '#f4ead2', bevel=0.004, gloss=0.15, shadow=0, outline=0.4)
    cv.mul(lines([((0.41 + k * 0.004, 0.733 + k * 0.007), (0.49, 0.733 + k * 0.007)) for k in range(3)] + [((0.51, 0.733 + k * 0.007), (0.59 + k * 0.004, 0.733 + k * 0.007)) for k in range(3)], 0.003), 0.3)
    cv.shape(ell(0.57, 0.735, 0.016), sk, bevel=0.005, gloss=0.3, shadow=0.25, outline=0.45)
    cv.shape(sline([(0.565, 0.745), (0.60, 0.70), (0.625, 0.66)], 0.008), '#fbfbf6', bevel=0.003, gloss=0.3, shadow=0.25, outline=0.45)
    cv.shape(rect(0.33, 0.73, 0.36, 0.75), '#2a2a2e', bevel=0.004, gloss=0.6, shadow=0.2)
    return fin(cv, 'silver', 'silver')


def _arpa_map(cv, pts, cols):
    links = [(0, 1), (0, 2), (1, 2), (0, 3)]
    lm = lines([(pts[i], pts[j]) for (i, j) in links], 0.024)
    cv.glow(lm, '#9fd0ff', 0.02, 0.5)
    cv.shape(lm, '#f2f6fa', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.45)
    for (x, y), c in zip(pts, cols):
        m = ell(x, y, 0.062)
        cv.glow(m, c, 0.04, 0.8)
        cv.shape(m, c, bevel=0.03, gloss=0.8, shadow=0.4, outline=0.6)
        cv.add('#ffffff', ell(x - 0.02, y - 0.022, 0.016, soft=2.0) * 0.6)


def hz_arpanet():
    cv = Canvas(70123)
    if ICON:
        cv.fill(rgrad(0.55, 0.55, 0.8, '#1a3a7a', '#060e2a'))
        land = spoly([(0.30, 0.08), (0.62, 0.08), (0.62, 0.22), (0.92, 0.22), (0.92, 0.92), (0.66, 0.92), (0.60, 0.86),
                      (0.52, 0.80), (0.44, 0.74), (0.36, 0.64), (0.30, 0.50), (0.24, 0.36), (0.22, 0.22)], 3)
        cv.over('#24508e', land * 0.8)
        cv.add('#6fa8e0', np.clip(land - shift(land, 0.006, 0.006), 0, 1) * 0.5)
        pts = [(0.34, 0.36), (0.44, 0.64), (0.58, 0.76), (0.78, 0.33)]
        pts = [(0.36, 0.38), (0.46, 0.64), (0.62, 0.74), (0.80, 0.34)]
        _arpa_map(cv, [pts[0], pts[1], pts[2], pts[3]], ['#4fe06a', '#3fd0ff', '#ffb43a', '#ff5ab0'])
        return fin(cv, 'gold', 'gold')
    # ---- splash: a university computer room, autumn 1969
    cv.fill(tex(cv, '#cfcbb8', 10, 0.1) * vgrad('#bfbfbf', '#ffffff', 0.0, 0.6))
    for x in np.arange(XMIN + 0.1, XMAX, 0.36):
        cv.shape(rect(x - 0.12, 0.0, x + 0.12, 0.03), '#f8f8f0', bevel=0.004, gloss=0.5, shadow=0.3)
        cv.add('#ffffff', ell(x, 0.03, 0.2, 0.08, soft=20) * 0.25)
    fl = band(0.80, 1.1)
    chk = ((np.floor((XN - 0.5) / (0.06 + 0.12 * (YN - 0.8)) ) + np.floor(1.0 / np.maximum(YN - 0.74, 0.01) * 0.6)) % 2)[..., None]
    cv.over(np.clip(full3('#b8bca8') * (0.82 + 0.18 * chk), 0, 1), fl)
    cv.mul(band(0.80, 0.815), 0.3)
    # the hand-drawn diagram on the wall
    pap = rect(0.33, 0.10, 0.67, 0.44)
    cv.shape(pap, '#fbfaf2', bevel=0.006, gloss=0.1, shadow=0.35)
    cv.shape(ells([(x, 0.10, 0.008, 0.008) for x in (0.35, 0.65)]), '#c83a30', bevel=0.003, shadow=0.2)
    cp = [(0.42, 0.20), (0.45, 0.35), (0.56, 0.38), (0.60, 0.19)]
    cv.over('#2a2a30', lines([(cp[0], cp[1]), (cp[0], cp[2]), (cp[1], cp[2]), (cp[0], cp[3])], 0.004))
    for (x, y) in cp:
        cv.over('#fbfaf2', ell(x, y, 0.028))
        cv.over('#2a2a30', ring(x, y, 0.028, 0.026, 0.004))
    if WIDE:
        # the host computer's tape drives
        for x0 in (-0.24, -0.10, 1.10):
            cv.shape(rect(x0, 0.22, x0 + 0.13, 0.82), '#c8ccd0', bevel=0.01, gloss=0.3, shadow=0.45)
            for (y, r) in ((0.32, 0.04), (0.45, 0.04)):
                cv.shape(ell(x0 + 0.065, y, r), '#2a2a30', bevel=0.01, gloss=0.5, shadow=0.2)
                cv.shape(ell(x0 + 0.065, y, r * 0.35), '#8a8e94', bevel=0.004, gloss=0.5, shadow=0)
            cv.shape(rect(x0 + 0.02, 0.56, x0 + 0.11, 0.78), '#2a3a5a', bevel=0.004, depth=-1, shadow=0, gloss=0.2)
    # the IMP: a refrigerator-sized cabinet, blue-grey
    imp = rect(0.04, 0.18, 0.30, 0.84)
    cv.shape(poly([(0.30, 0.18), (0.34, 0.20), (0.34, 0.83), (0.30, 0.84)]), '#4a5a6e', bevel=0.006, gloss=0.2, shadow=0.45)
    cv.shape(imp, vgrad('#7e94ac', '#5a6e86', 0.18, 0.84), bevel=0.012, gloss=0.35, shadow=0.45, grad=0)
    cv.shape(rect(0.07, 0.24, 0.27, 0.38), '#2a3442', bevel=0.004, depth=-1, shadow=0, gloss=0.1)
    for r in range(3):
        for c in range(8):
            x, y = 0.09 + c * 0.023, 0.27 + r * 0.04
            on = (r * 3 + c) % 4 != 0
            cv.add('#ffcf5a' if on else '#5a4a2a', ell(x, y, 0.006, soft=1.2))
    cv.shape(rects([(0.08 + c * 0.024, 0.42, 0.09 + c * 0.024, 0.45) for c in range(8)]), '#e8ecf0', bevel=0.002, gloss=0.6, shadow=0.2, outline=0.3, ow=0.002)
    cv.mul(rects([(0.07, y, 0.27, y + 0.008) for y in np.arange(0.55, 0.80, 0.03)]), 0.3)
    # the teleprinter on its stand
    tx = 0.12
    cv.shape(rect(0.72 + tx, 0.62, 0.92 + tx, 0.84), '#a89e86', bevel=0.008, gloss=0.2, shadow=0.45)
    cv.shape(rect(0.71 + tx, 0.50, 0.93 + tx, 0.63), '#d8cfb4', bevel=0.014, gloss=0.35, shadow=0.45)
    cv.shape(poly([(0.73 + tx, 0.58), (0.91 + tx, 0.58), (0.92 + tx, 0.62), (0.72 + tx, 0.62)]), '#3a3a3e', bevel=0.004, gloss=0.3, shadow=0)
    cv.add('#d8d8d0', ells([(0.745 + tx + c * 0.02, 0.595 + r * 0.012, 0.004, 0.003) for r in range(2) for c in range(9)], soft=0.8) * 0.7)
    cv.shape(ell(0.82 + tx, 0.50, 0.06, 0.025), '#ece8dc', bevel=0.008, gloss=0.3, shadow=0.3)
    ppr = poly([(0.77 + tx, 0.50), (0.87 + tx, 0.50), (0.88 + tx, 0.36), (0.86 + tx, 0.32), (0.78 + tx, 0.33)])
    cv.shape(ppr, '#fbfbf4', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.4)
    cv.mul(lines([((0.785 + tx, y), (0.865 + tx, y)) for y in np.arange(0.36, 0.49, 0.018)], 0.003) * ppr, 0.25)
    # the programmers: one at the teleprinter on a stool, two at the IMP and the diagram
    sk1, sk2 = '#e8b48e', '#b07850'
    sx = 0.70
    cv.shape(rect(sx - 0.05, 0.80, sx + 0.05, 0.825), '#3a3a3e', bevel=0.004, shadow=0.3)
    cv.shape(rect(sx - 0.008, 0.825, sx + 0.008, 0.97), '#3a3a3e', bevel=0.003, shadow=0.3)
    cv.shape(ell(sx, 0.975, 0.05, 0.012), '#3a3a3e', bevel=0.003, shadow=0.2)
    s = 0.50
    body(cv, (sx + 0.03, 0.60), (sx, 0.78), s, d=1, arms=([(0.80, 0.70), (0.86, 0.615)], [(0.82, 0.68), (0.90, 0.61)]),
         legs=([(0.79, 0.79), (0.80, 0.95)], [(0.80, 0.80), (0.82, 0.955)]), cloth='#f4f4f0', skin=sk1, legc='#3a4250',
         shoe='#1e1a18', sleeve=0.55, head=(sx + 0.045, 0.545))
    hd(cv, sx + 0.045, 0.545, 0.045, sk1, d=1, expr='calm', hair='short', hairc='#5a3a1e', look=(1, 0.6))
    man(cv, 0.40, 0.98, 0.56, -1, '#eef0f4', skin=sk2, legc='#2a2a30', arms=([(0.10, 0.58), (0.12, 0.46)], [(0.16, 0.66), (0.28, 0.70)]),
        expr='calm', hair='short', hairc='#1a1410', look=(1, 0))
    man(cv, 0.54, 0.98, 0.54, -1, '#f2efe6', skin=sk1, legc='#5a4a3a', arms=([(0.04, 0.58), (0.06, 0.46)], [(0.10, 0.80), (0.20, 0.98)]),
        expr='happy', hair='long', hairc='#7a4a20', look=(0.5, -1))
    return fin(cv, 'gold', 'gold')


# ============================================================== registry
ICONS = {
    'hz_tech_signaling': hz_tech_signaling,
    'hz_tech_tokens_and_seals': hz_tech_tokens_and_seals,
    'hz_tech_the_codex': hz_tech_the_codex,
    'hz_tech_woodblock_printing': hz_tech_woodblock_printing,
    'hz_tech_semaphore_lines': hz_tech_semaphore_lines,
    'hz_tech_typewriter': hz_tech_typewriter,
    'hz_tech_packet_switching': hz_tech_packet_switching,
    'hz_tech_hypertext': hz_tech_hypertext,
    'hz_tech_interplanetary_internet': hz_tech_interplanetary_internet,
    'hz_signal_drums': hz_signal_drums,
    'hz_sealed_storehouse': hz_sealed_storehouse,
    'hz_parchment_maker': hz_parchment_maker,
    'hz_bindery': hz_bindery,
    'hz_st_catherines_library': hz_st_catherines_library,
    'hz_block_printing_house': hz_block_printing_house,
    'hz_tripitaka_koreana': hz_tripitaka_koreana,
    'hz_eanna_archive': hz_eanna_archive,
    'hz_semaphore_tower': hz_semaphore_tower,
    'hz_chappe_telegraph_line': hz_chappe_telegraph_line,
    'hz_typing_pool': hz_typing_pool,
    'hz_stationers_hall': hz_stationers_hall,
    'hz_packet_exchange': hz_packet_exchange,
    'hz_arpanet': hz_arpanet,
    'hz_web_publishing_house': hz_web_publishing_house,
    'hz_deep_space_ground_station': hz_deep_space_ground_station,
    'hz_bundle_relay_station': hz_bundle_relay_station,
}

SPLASH = ['hz_st_catherines_library', 'hz_tripitaka_koreana', 'hz_eanna_archive', 'hz_chappe_telegraph_line',
          'hz_stationers_hall', 'hz_arpanet']

if __name__ == '__main__':
    from sheet import run
    keys = None
    if len(sys.argv) == 1 and MODE == 'splash':
        keys = SPLASH
    run('icons_r7_tw', 'r7_tw', procs=6, keys=keys)
