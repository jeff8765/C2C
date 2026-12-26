"""Horizons round 7 "Tapestry", batch TC - the Chart (maps, travel, position): painter TC.

7 technology emblems (fin(cv, 'azure')), 9 ordinary buildings (bronze before the Industrial era, steel after,
the orbital Pulsar Timing Station steel), 4 World Wonders (gold) and the thread's capstone National Wonder, the
Royal Geographical Society (silver) - the wonders as icon + splash from ONE scene function.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from paint import *
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, bez, blade, lattice, globe
from icons_r6_outbound import rotf, starfield, sunstar, orb, human, lump

ICON = (MODE == 'icon')


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def texture(cv, m, scale=20, amt=0.22, oct=3):
    """Mottle a surface: darken and lighten inside mask m with smooth noise."""
    n = noise(cv.rng, scale, oct)
    cv.mul(m * np.clip((n - 0.5) * 2.2, 0, 1), amt)
    cv.add('#ffffff', m * np.clip((0.5 - n) * 2.2, 0, 1) * amt * 0.35)


def bricks(cv, m, row=0.026, a=0.28, col=None):
    """Brick / block joints inside mask m."""
    r = np.floor(YN / row)
    hj = (np.mod(YN / row, 1.0) < 0.14)
    vj = (np.mod((XN + (r % 2) * row) / (row * 2.0), 1.0) < 0.07)
    j = np.clip(blur((hj | vj).astype(np.float32), 0.0015), 0, 1)
    if col:
        cv.over(col, m * j * a)
    else:
        cv.mul(m * j, a)


def scallop(cv, cx, cy, r, ang=0.0, col='#f6efe2', groove=None, n=9, spread=60, sh=0.4, depth=1.0, ol=0.6):
    """Scallop shell, hinge with its two 'ears' up (in the local frame), the ribbed fan opening downward.
    ang = rotation in degrees counter-clockwise. Returns the shell mask."""
    P = rotf(cx, cy, ang)
    hy = -0.55 * r
    R = 1.08 * r
    fan = [P(0, hy)]
    for i in range(n * 4 + 1):
        a = math.radians(90 - spread + 2 * spread * i / (n * 4))
        fan.append(P(R * math.cos(a), hy + R * math.sin(a)))
    tips, edges = [], []
    for i in range(n):
        a = math.radians(90 - spread + 2 * spread * (i + 0.5) / n)
        tips.append(P(R * math.cos(a), hy + R * math.sin(a)))
    for i in range(1, n):
        a = math.radians(90 - spread + 2 * spread * i / n)
        edges.append(P(R * 0.99 * math.cos(a), hy + R * 0.99 * math.sin(a)))
    br = R * math.radians(2 * spread / n) * 0.55
    m = union(poly(fan), ells([(x, y, br, br) for (x, y) in tips]),
              polys([[P(-0.36 * r, hy - 0.05 * r), P(0.36 * r, hy - 0.05 * r), P(0.15 * r, hy + 0.24 * r), P(-0.15 * r, hy + 0.24 * r)]]))
    cv.shape(m, col, bevel=r * 0.22, depth=depth, gloss=0.45, shadow=sh, outline=ol, ow=mw(0.012, max(0.003, r * 0.03)))
    g = groove or darken(col, 0.45)
    w = mw(max(0.011, r * 0.05), max(0.0025, r * 0.035))
    gm = lines([(P(0, hy + 0.2 * r), e) for e in edges], w)
    cv.over(g, gm * m * 0.75)
    hl = lines([(P(0, hy + 0.3 * r), t) for t in tips], w * 0.8)
    cv.add('#ffffff', hl * m * 0.22)
    cv.over(g, line([P(-0.30 * r, hy + 0.2 * r), P(0.30 * r, hy + 0.2 * r)], w) * m * 0.5)
    return m


def cowrie(cv, x, y, s, deg, col='#f7f1e4'):
    m = rot(ell(x, y, s, s * 0.62), deg, x, y)
    cv.shape(m, col, bevel=s * 0.55, depth=1.3, gloss=0.6, shadow=0.55, outline=0.6, ow=mw(0.009, 0.004),
             sh_off=(0.006, 0.010), sh_blur=0.008)
    cv.over('#5a4030', rot(line([(x - s * 0.62, y + s * 0.08), (x + s * 0.62, y + s * 0.08)], max(mw(0.007, 0.002), s * 0.14)), deg, x, y) * 0.8)
    return m


def compass_rose(cv, cx, cy, r, c1='#1c1814', c2='#b82a22', ring_=True):
    if ring_:
        cv.over(c1, ring(cx, cy, r * 0.62, r * 0.62, mw(0.010, max(0.002, r * 0.04))) * 0.85)
    cv.shape(star(cx, cy, r * 0.72, 4, 0.30, rot=-math.pi / 4), c2, bevel=r * 0.1, gloss=0.2, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
    cv.shape(star(cx, cy, r, 4, 0.24, rot=-math.pi / 2), c1, bevel=r * 0.1, gloss=0.2, shadow=0, outline=0.4, ow=mw(0.008, 0.003))
    cv.shape(ell(cx, cy, r * 0.12), '#f0e6c8', bevel=0, shadow=0, outline=0.5, ow=0.004)


def dividers(cv, hinge, tip1, tip2, w, col='#d4a84a', steel='#c8ccd2'):
    """Pair of dividers: two tapering legs from a hinge, steel points, a round head."""
    for tip in (tip2, tip1):
        L = math.hypot(tip[0] - hinge[0], tip[1] - hinge[1])
        k = 0.82
        mid = (hinge[0] + (tip[0] - hinge[0]) * k, hinge[1] + (tip[1] - hinge[1]) * k)
        leg = blade([hinge, mid], w, w * 0.55)
        cv.shape(leg, col, bevel=w * 0.35, gloss=0.6, shadow=0.35, outline=0.6, ow=mw(0.008, 0.003))
        pt = blade([mid, tip], w * 0.5, w * 0.05)
        cv.shape(pt, steel, bevel=w * 0.15, gloss=0.5, shadow=0.25, outline=0.5, ow=mw(0.006, 0.003))
    cv.shape(ell(hinge[0], hinge[1], w * 0.95), lighten(col, 0.1), bevel=w * 0.4, gloss=0.7, shadow=0.2, outline=0.6, ow=mw(0.008, 0.003))
    cv.over(darken(col, 0.5), ell(hinge[0], hinge[1], w * 0.3))


def theodolite(cv, cx, hy, s, brass='#d8aa48', tele_ang=8.0, dark='#5a4220'):
    """Brass theodolite seen from the side: tribrach, graduated horizontal circle, A-frame standard,
    telescope on its trunnion with the vertical circle in front.  hy = level of the horizontal circle,
    s = scale (the instrument is about 0.36 * s tall)."""
    ow = mw(0.009, 0.004)
    # tribrach with levelling screws
    cv.shape(poly([(cx - 0.10 * s, hy + 0.02 * s), (cx + 0.10 * s, hy + 0.02 * s), (cx + 0.13 * s, hy + 0.075 * s), (cx - 0.13 * s, hy + 0.075 * s)]),
             darken(brass, 0.25), bevel=0.012 * s, gloss=0.4, shadow=0.3, outline=0.6, ow=ow)
    cv.shape(ells([(cx + u * s, hy + 0.085 * s, 0.022 * s, 0.022 * s) for u in (-0.10, 0.0, 0.10)]), darken(brass, 0.1), bevel=0.01 * s, gloss=0.5, shadow=0, outline=0.5, ow=ow)
    # horizontal circle
    hc = ell(cx, hy, 0.17 * s, 0.05 * s)
    cv.shape(hc, brass, bevel=0.02 * s, gloss=0.6, shadow=0.3, outline=0.6, ow=ow)
    cv.over('#f6f0dc', ring(cx, hy + 0.004 * s, 0.135 * s, 0.035 * s, 0.012 * s) * (YN > hy) * 0.7)
    tick = lines([((cx + 0.135 * s * math.cos(a), hy + 0.035 * s * math.sin(a)), (cx + 0.15 * s * math.cos(a), hy + 0.042 * s * math.sin(a)))
                  for a in np.linspace(0.15, math.pi - 0.15, 14)], mw(0.006, max(0.0018, 0.005 * s)))
    cv.over(darken(brass, 0.6), tick * 0.7)
    # far standard
    ty = hy - 0.19 * s
    cv.shape(poly([(cx + 0.02 * s, hy - 0.01 * s), (cx + 0.10 * s, hy - 0.01 * s), (cx + 0.035 * s, ty), (cx + 0.005 * s, ty)]),
             darken(brass, 0.35), bevel=0.01 * s, gloss=0.3, shadow=0, outline=0.5, ow=ow)
    # telescope
    P = rotf(cx, ty, tele_ang)
    tube = polys([[P(-0.20 * s, -0.026 * s), P(0.20 * s, -0.034 * s), P(0.20 * s, 0.034 * s), P(-0.20 * s, 0.026 * s)]])
    cv.shape(tube, brass, bevel=0.022 * s, depth=1.4, gloss=0.7, shadow=0.3, outline=0.65, ow=ow)
    obj = polys([[P(0.15 * s, -0.045 * s), P(0.24 * s, -0.048 * s), P(0.24 * s, 0.048 * s), P(0.15 * s, 0.045 * s)]])
    cv.shape(obj, darken(brass, 0.12), bevel=0.018 * s, gloss=0.6, shadow=0, outline=0.6, ow=ow)
    cv.over('#1a2430', polys([[P(0.235 * s, -0.036 * s), P(0.245 * s, -0.036 * s), P(0.245 * s, 0.036 * s), P(0.235 * s, 0.036 * s)]]) * 0.9)
    eye = polys([[P(-0.27 * s, -0.016 * s), P(-0.19 * s, -0.02 * s), P(-0.19 * s, 0.02 * s), P(-0.27 * s, 0.016 * s)]])
    cv.shape(eye, '#3a3028', bevel=0.01 * s, gloss=0.5, shadow=0, outline=0.6, ow=ow)
    # vertical circle on the near side
    vc = ell(cx, ty, 0.095 * s)
    cv.shape(sub(vc, ell(cx, ty, 0.07 * s)), brass, bevel=0.012 * s, gloss=0.7, shadow=0.25, outline=0.6, ow=ow)
    sp = lines([((cx - 0.075 * s * math.cos(a), ty - 0.075 * s * math.sin(a)), (cx + 0.075 * s * math.cos(a), ty + 0.075 * s * math.sin(a))) for a in (0.3, 1.87)],
               max(mw(0.010, 0.002), 0.014 * s))
    cv.shape(sp, darken(brass, 0.15), bevel=0.005 * s, gloss=0.4, shadow=0, outline=0.4, ow=ow)
    # near standard (A frame) with a level vial on top
    a_ = poly([(cx - 0.11 * s, hy - 0.005 * s), (cx - 0.02 * s, ty + 0.02 * s), (cx + 0.02 * s, ty + 0.02 * s), (cx + 0.06 * s, hy - 0.005 * s)])
    hole = poly([(cx - 0.065 * s, hy - 0.02 * s), (cx - 0.01 * s, ty + 0.08 * s), (cx + 0.025 * s, hy - 0.02 * s)])
    cv.shape(sub(a_, hole), brass, bevel=0.012 * s, gloss=0.5, shadow=0.3, outline=0.6, ow=ow)
    cv.shape(ell(cx, ty, 0.03 * s), lighten(brass, 0.15), bevel=0.012 * s, gloss=0.8, shadow=0, outline=0.6, ow=ow)
    vial = rrect(cx - 0.07 * s, hy - 0.065 * s, cx + 0.03 * s, hy - 0.04 * s, 0.01 * s)
    cv.shape(vial, '#7fd0a0', bevel=0.008 * s, gloss=0.8, shadow=0, outline=0.5, ow=ow)


def tripod(cv, cx, top, base, spread, col='#7a5432', shoe='#c89a48'):
    w = mw(0.034, 0.012) * (1 if ICON else spread / 0.25)
    legs = [((cx - 0.02, top), (cx - spread, base)), ((cx + 0.02, top), (cx + spread * 0.92, base - 0.01)),
            ((cx, top), (cx + spread * 0.12, base + 0.03))]
    for k, (p, q) in enumerate(legs):
        lm = blade([p, q], w, w * 0.6)
        cv.shape(lm, col if k != 2 else lighten(col, 0.08), bevel=w * 0.3, gloss=0.3, shadow=0.3, outline=0.6, ow=mw(0.009, 0.004))
        cv.shape(blade([(p[0] + (q[0] - p[0]) * 0.9, p[1] + (q[1] - p[1]) * 0.9), q], w * 0.6, w * 0.2), shoe, bevel=0.004,
                 gloss=0.5, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    cv.shape(ell(cx, top, spread * 0.42, spread * 0.12), darken(col, 0.15), bevel=0.01, gloss=0.3, shadow=0.2, outline=0.6, ow=mw(0.009, 0.004))


def palm(cv, x, base, s, lean=0.0, leaf='#3f8a3c', trunk='#8a6a44'):
    """Coconut palm with a curved trunk and drooping fronds."""
    tx, ty = x + lean * s, base - s
    cv.shape(blade(bez((x, base), (x + lean * s * 0.1, base - s * 0.55), (tx, ty), 10), s * 0.075, s * 0.045), trunk,
             bevel=0.006, gloss=0.2, shadow=0.2, outline=0.5, ow=mw(0.008, 0.004))
    fr = Z()
    for a in (-170, -140, -110, -75, -40, -10, 25, 160, 205):
        r_ = math.radians(a)
        ex, ey = tx + s * 0.48 * math.cos(r_), ty + s * 0.48 * math.sin(r_) + s * 0.22
        mx, my = tx + s * 0.28 * math.cos(r_), ty + s * 0.28 * math.sin(r_) - s * 0.04
        fr = union(fr, blade(bez((tx, ty), (mx, my), (ex, ey), 8), s * 0.11, s * 0.01))
    cv.shape(fr, leaf, bevel=0.008, gloss=0.25, shadow=0.2, outline=0.5, ow=mw(0.008, 0.004))
    cv.shape(ells([(tx - s * 0.03, ty + s * 0.04, s * 0.03, s * 0.03), (tx + s * 0.03, ty + s * 0.05, s * 0.03, s * 0.03)]), '#6a4a2a',
             bevel=0.004, shadow=0, outline=0.4, ow=0.004)


def voyaging_canoe(cv, cx, base, s, d=1, sail=True, hull='#5a3820', sailc='#e6d2a0', dim=0.0, rim=None):
    """Polynesian double-hulled voyaging canoe in side view with a crab-claw sail."""
    def P(u, v):
        return (cx + d * u * s, base + v * s)
    hp = [(-0.52, -0.16), (-0.44, -0.08), (0.40, -0.08), (0.54, -0.18), (0.50, -0.02), (0.38, 0.02), (-0.38, 0.02), (-0.48, -0.03)]
    far = polys([[P(u + 0.05, v - 0.05) for (u, v) in hp]])
    cv.shape(far, darken(hull, 0.35 + dim), bevel=0.01 * s, gloss=0.2, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
    deck = polys([[P(-0.30, -0.13), P(0.30, -0.13), P(0.33, -0.08), P(-0.27, -0.08)]])
    cv.shape(deck, darken('#a07a4a', dim), bevel=0.006 * s, gloss=0.2, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
    if sail:
        # crab-claw sail: two curved spars from one foot, the claws hooking inward, a deep crescent between them
        foot = P(0.02, -0.10)
        lt, rt = P(-0.18, -0.84), P(0.20, -0.90)
        lsp = bez(foot, P(-0.40, -0.52), lt, 14)
        rsp = bez(foot, P(0.42, -0.50), rt, 14)
        top = bez(rt, P(0.02, -0.46), lt, 14)
        sm = polys([lsp + top[1:] + rsp[::-1][1:]])
        cv.shape(sm, darken(sailc, dim), bevel=0.03 * s, depth=0.8, gloss=0.15, shadow=0.15, outline=0.55, ow=mw(0.008, 0.003))
        cv.over(darken(sailc, 0.25 + dim), lines([(foot, P(-0.16, -0.50)), (foot, P(0.16, -0.52)), (foot, P(0.0, -0.40))], max(0.002, 0.008 * s)) * sm * 0.5)
        sp = lines([lsp, rsp], max(mw(0.010, 0.003), 0.018 * s))
        cv.shape(sp, darken('#6a4a2a', dim), bevel=0, shadow=0, outline=0.4, ow=0.004)
        if rim:
            cv.add(rim, np.clip(sm - shift(sm, -0.004 * d, 0.0), 0, 1) * 0.5)
    near = polys([[P(u, v) for (u, v) in hp]])
    cv.shape(near, darken(hull, dim), bevel=0.012 * s, gloss=0.3, shadow=0, outline=0.6, ow=mw(0.008, 0.003))
    cv.over('#c8a060', line([P(-0.40, -0.06), P(0.42, -0.06)], max(0.002, 0.012 * s)) * near * 0.6)


def ahu(cv, x0, x1, top, base, rng, col='#7a7c7e', sizes=(0.05, 0.085)):
    """A marae platform faced with a row of upright basalt slabs."""
    cv.shape(rect(x0, top + (base - top) * 0.2, x1, base), darken(col, 0.45), bevel=0, shadow=0.4, outline=0.5)
    x = x0
    k = 0
    while x < x1 - 0.005:
        w = sizes[0] + (sizes[1] - sizes[0]) * rng.random()
        w = min(w, x1 - x)
        hgt = (base - top) * (0.72 + 0.28 * rng.random()) * (1.18 if k % 4 == 1 else 1.0)
        y0 = base - hgt
        sl = poly([(x + 0.003, base), (x + 0.002, y0 + 0.012), (x + w * 0.35, y0), (x + w - 0.003, y0 + 0.008), (x + w - 0.002, base)])
        c = mix(col, '#9a9690' if rng.random() < 0.5 else '#5e6064', 0.3 * rng.random())
        cv.shape(sl, c, bevel=mw(0.014, 0.006), gloss=0.15, shadow=0.15, outline=0.6, ow=mw(0.009, 0.0035))
        x += w
        k += 1


def paving(cv, m, col, rng, scale=34, a=0.35):
    """Irregular flagstones inside mask m."""
    n1 = noise(rng, scale * 0.25, 2)
    gx = np.sin(XN * scale + n1 * 4)
    gy = np.sin(YN * scale * 1.6 + n1 * 5 + np.floor(XN * scale / math.pi) * 1.3)
    j = np.clip((0.16 - np.minimum(np.abs(gx), np.abs(gy))) * 9, 0, 1)
    cv.over(np.clip(full3(col) * (0.9 + 0.2 * noise(rng, scale * 0.6, 2))[..., None], 0, 1), m)
    cv.mul(m * j, a)


def tile_floor(cv, y0, vx, vy, col, joint='#3a2014', a=0.45, rows=7, n=40):
    """Tiled floor in one-point perspective from y0 down to the bottom, vanishing point (vx, vy)."""
    m = band(y0, 1.02)
    cv.over(np.clip(vgrad(darken(col, 0.25), lighten(col, 0.04), y0, 1.0) * (0.92 + 0.14 * noise(cv.rng, 18, 2))[..., None], 0, 1), m)
    h = 1.0 - vy
    z0 = h / max(1e-3, y0 - vy)
    ls = []
    for z in np.geomspace(1.0, z0, rows)[:-1]:
        y = vy + h / z
        ls.append(((XMIN - 0.1, y), (XMAX + 0.1, y)))
    for xb in np.linspace(vx - 3.0, vx + 3.0, n):
        t = (y0 - vy) / h
        ls.append(((vx + (xb - vx) * t, y0), (xb, 1.0)))
    cv.over(joint, lines(ls, mw(0.008, 0.0025)) * m * a)


def flagstones(cv, m, col, rng, y0, n=60, joint=0.006, a=0.5, persp=2.5):
    """Irregular flagstones (Voronoi cells, flattened with distance) inside mask m, which starts at y0."""
    k = 1.0 + persp * np.clip(1.0 - (YN - y0) / max(1e-3, 1.0 - y0), 0, 1)
    d1 = np.full(YN.shape, 9.0, np.float32)
    d2 = np.full(YN.shape, 9.0, np.float32)
    cid = np.zeros(YN.shape, np.float32)
    for i in range(n):
        sx = XMIN + (XMAX - XMIN) * rng.random()
        sy = y0 + (1.02 - y0) * rng.random() ** 1.6
        d = (XN - sx) ** 2 + ((YN - sy) * k * 1.6) ** 2
        closer = d < d1
        d2 = np.where(closer, d1, np.minimum(d2, d))
        cid = np.where(closer, rng.random(), cid)
        d1 = np.where(closer, d, d1)
    j = np.clip(1 - (np.sqrt(d2) - np.sqrt(d1)) / (joint * 2), 0, 1)
    base = full3(col) * (0.86 + 0.22 * cid[..., None]) * (0.94 + 0.1 * noise(rng, 30, 2))[..., None]
    cv.over(np.clip(base, 0, 1), m)
    cv.mul(m * j, a)


def oil_lamp(cv, x, y, s, col='#b8643a', flame=True):
    body = union(ell(x, y, s * 0.5, s * 0.24), poly([(x + s * 0.2, y - s * 0.12), (x + s * 0.72, y - s * 0.06), (x + s * 0.76, y + s * 0.05), (x + s * 0.2, y + s * 0.15)]))
    handle = ring(x - s * 0.55, y - s * 0.03, s * 0.12, s * 0.10, s * 0.07)
    cv.shape(union(body, handle), col, bevel=s * 0.14, gloss=0.35, shadow=0.45, outline=0.6, ow=mw(0.009, 0.004))
    cv.over(darken(col, 0.6), ell(x - s * 0.05, y - s * 0.09, s * 0.13, s * 0.05) * 0.9)
    if flame:
        fx, fy = x + s * 0.72, y - s * 0.07
        cv.glow(ell(fx, fy - s * 0.25, s * 0.35), '#ffb040', s * 1.2, 0.9)
        K.flame(cv, fx, fy, s * 0.62, glow=False)


def horse(cv, x, base, s, d=1, col='#7a4a28', mane='#2a1a10', dim=0.0):
    """Standing horse in profile, facing d. x = middle of the body, s = height to the top of the head."""
    def P(u, v):
        return (x + d * u * s, base + v * s)
    c = darken(col, dim)
    ow = mw(0.009, 0.004)
    lw = s * 0.07
    far = lines([(P(0.20, -0.50), P(0.24, -0.04)), (P(-0.30, -0.52), P(-0.34, -0.04))], lw)
    cv.shape(far, darken(c, 0.3), bevel=lw * 0.3, gloss=0.2, shadow=0.3, outline=0.6, ow=ow)
    tail = blade(bez(P(-0.40, -0.66), P(-0.52, -0.55), P(-0.48, -0.26), 10), s * 0.07, s * 0.02)
    cv.shape(tail, mane, bevel=0.004, gloss=0.2, shadow=0, outline=0.5, ow=ow)
    bodym = union(ell(*P(0.0, -0.62), s * 0.36, s * 0.15), ell(*P(0.26, -0.62), s * 0.14, s * 0.155), ell(*P(-0.27, -0.63), s * 0.15, s * 0.16))
    neck = polys([[P(0.20, -0.72), P(0.38, -0.98), P(0.50, -0.92), P(0.40, -0.56)]])
    head = blade([P(0.44, -0.97), P(0.62, -0.74)], s * 0.13, s * 0.08)
    ears = polys([[P(0.40, -0.96), P(0.42, -1.06), P(0.46, -0.97)]])
    legs = lines([(P(0.26, -0.55), P(0.27, -0.04)), (P(-0.24, -0.55), P(-0.25, -0.04))], lw)
    allm = union(bodym, neck, head, ears, legs)
    cv.shape(allm, c, bevel=s * 0.05, gloss=0.3, shadow=0.35, outline=0.6, ow=ow)
    cv.shape(blade(bez(P(0.38, -1.00), P(0.28, -0.90), P(0.20, -0.74), 8), s * 0.07, s * 0.03), mane, bevel=0.004, gloss=0.2, shadow=0, outline=0.4, ow=ow)
    cv.over('#1a120c', ells([(*P(0.27, -0.03), s * 0.04, s * 0.03), (*P(-0.25, -0.03), s * 0.04, s * 0.03)]) * 0.9)
    cv.over('#111111', ell(*P(0.50, -0.90), s * 0.016) * 0.9)
    return P


def galleon(cv, cx, base, s, d=1, hull='#6a4426', sailc='#efe4c8', trim='#d8a840', dim=0.0, pennant='#b8282a'):
    """Sixteenth-century galleon in side view, bow towards d. base = waterline, s = height of the main mast."""
    def P(u, v):
        return (cx + d * u * s, base + v * s)
    ow = mw(0.008, 0.003)
    mw_ = max(mw(0.012, 0.003), 0.012 * s)
    masts = [(0.24, -0.92), (-0.02, -1.0), (-0.28, -0.80)]
    cv.shape(lines([(P(u, -0.20), P(u, v)) for (u, v) in masts] + [(P(0.42, -0.30), P(0.66, -0.48))], mw_), darken('#5a3a1e', dim),
             bevel=0, shadow=0, outline=0.4, ow=ow)
    sails = []
    for (u, top, bot, hw) in ((0.24, -0.86, -0.64, 0.12), (0.24, -0.60, -0.34, 0.16), (-0.02, -0.94, -0.70, 0.13), (-0.02, -0.66, -0.36, 0.18)):
        sails.append(polys([[P(u - hw, top), P(u + hw, top), P(u + hw * 1.06, bot), P(u, bot + 0.03), P(u - hw * 1.06, bot)]]))
    lat = polys([[P(-0.28, -0.76), P(-0.12, -0.36), P(-0.44, -0.36)]])
    for sm in sails + [lat]:
        cv.shape(sm, darken(sailc, dim), bevel=0.02 * s, depth=0.9, gloss=0.15, shadow=0.15, outline=0.55, ow=ow)
    hp = [(-0.50, -0.42), (-0.36, -0.42), (-0.34, -0.30), (0.20, -0.26), (0.24, -0.33), (0.40, -0.33), (0.48, -0.27),
          (0.36, -0.04), (-0.38, 0.0), (-0.46, -0.18)]
    hm = polys([[P(u, v) for (u, v) in hp]])
    cv.shape(hm, darken(hull, dim), bevel=0.02 * s, gloss=0.3, shadow=0.25, outline=0.65, ow=ow)
    cv.over(darken(trim, dim), lines([[P(-0.47, -0.25), P(-0.30, -0.22), P(0.30, -0.18), P(0.44, -0.22)]], max(0.003, 0.02 * s)) * hm * 0.9)
    cv.over('#1a120c', ells([(*P(u, -0.13), 0.012 * s, 0.012 * s) for u in np.linspace(-0.28, 0.26, 6)]) * hm * 0.8)
    pen = Z()
    for (u, v) in masts:
        pen = union(pen, polys([[P(u, v), P(u + 0.13, v + 0.025), P(u, v + 0.05)]]))
    cv.shape(pen, darken(pennant, dim), bevel=0, shadow=0, outline=0.4, ow=ow)
    return hm


def obelisk_globe(cv, cx, base, h, w, col='#9a9a98', globec='#b07a3a'):
    """Slim stone obelisk on a stepped plinth, crowned by a bronze globe."""
    ow = mw(0.010, 0.004)
    cv.shape(rect(cx - w * 1.15, base - h * 0.08, cx + w * 1.15, base), darken(col, 0.1), bevel=0.012, gloss=0.2, shadow=0.45, outline=0.6, ow=ow)
    cv.shape(rect(cx - w * 0.85, base - h * 0.16, cx + w * 0.85, base - h * 0.08), col, bevel=0.01, gloss=0.2, shadow=0.3, outline=0.6, ow=ow)
    shaft = poly([(cx - w * 0.55, base - h * 0.16), (cx + w * 0.55, base - h * 0.16), (cx + w * 0.36, base - h * 0.86), (cx - w * 0.36, base - h * 0.86)])
    cv.shape(shaft, col, bevel=w * 0.25, gloss=0.25, shadow=0.4, outline=0.65, ow=ow)
    cv.mul(shaft * (XN > cx) * 0.35, 1.0)
    texture(cv, shaft, 30, 0.18)
    cap = rect(cx - w * 0.45, base - h * 0.89, cx + w * 0.45, base - h * 0.85)
    cv.shape(cap, lighten(col, 0.08), bevel=0.006, gloss=0.3, shadow=0, outline=0.6, ow=ow)
    gr = w * 0.62
    gy = base - h * 0.89 - gr * 0.92
    cv.glow(ell(cx, gy, gr), '#ffe0a0', gr * 0.8, 0.25)
    cv.shape(ell(cx, gy, gr), globec, bevel=gr * 0.6, depth=1.5, gloss=0.7, shadow=0.2, outline=0.65, ow=ow)
    cv.over(darken(globec, 0.45), union(arc(cx, gy, gr, gr * 0.3, 0, 180, mw(0.008, 0.003)), arc(cx, gy, gr * 0.45, gr, 270, 450, mw(0.008, 0.003))) * 0.6)


def wavyband(y_top, y_bot, amp, freq, phase, xm):
    t = y_top + amp * np.sin(XN * freq + phase)
    b = y_bot + amp * np.sin(XN * freq * 0.7 + phase + 1.3)
    return np.clip((YN - t) * U / 1.2, 0, 1) * np.clip((b - YN) * U / 1.2, 0, 1) * xm


def peut_strip(cv, x0, x1, y0, y1, ang=0.0, rc=(0.5, 0.5), rollers=True, rome=0.62, seed_off=0.0):
    """The Peutinger road map as a long narrow parchment strip: sea bands above and below, red roads with their
    hooks and little twin-towered stations, mountain chains, Rome enthroned in her medallion."""
    R = (lambda m: rot(m, ang, rc[0], rc[1])) if ang else (lambda m: m)
    h = y1 - y0
    L = x1 - x0
    rng = cv.rng
    base = rect(x0, y0, x1, y1)
    sm = R(base)
    cv.mul(blur(shift(sm, 0.012, 0.022), 0.016), 0.6)
    cv.over(np.clip(vgrad('#f2e4c0', '#dcc898', y0 - 0.2, y1 + 0.2) * (0.9 + 0.18 * noise(rng, 18, 3))[..., None], 0, 1), sm)
    xm = base
    sea1 = wavyband(y0 + 0.08 * h, y0 + 0.24 * h, 0.035 * h, 60, seed_off, xm)
    sea2 = wavyband(y0 + 0.78 * h, y0 + 0.93 * h, 0.03 * h, 47, seed_off + 2.0, xm)
    seac = '#9cc8a4'
    seas = union(sea1, sea2)
    cv.over(seac, R(seas) * 0.95)
    cv.over(darken(seac, 0.45), R(np.clip(np.clip(blur(seas, mw(0.004, 0.0015)) * 2.2, 0, 1) - seas, 0, 1)) * 0.7)
    # mountain chains: brown humps
    hump = []
    for i in range(int(L / mw(0.07, 0.035))):
        if rng.random() < 0.55:
            xx = x0 + L * rng.random()
            yy = y0 + h * (0.30 + 0.06 * rng.random() if rng.random() < 0.5 else 0.70 + 0.05 * rng.random())
            hump.append([(xx - 0.025 * h * 6, yy), (xx, yy - 0.05 * h * 2.4), (xx + 0.025 * h * 6, yy)])
    if hump:
        hm = polys(hump) * xm
        cv.over('#b88a58', R(hm) * 0.9)
    # roads with their characteristic hooks
    road = Z()
    stations = []
    for (yr, k0) in ((0.44, 0), (0.60, 1)):
        pts = []
        n = int(L / mw(0.09, 0.05)) + 1
        for i in range(n + 1):
            xx = x0 + L * i / n
            yy = y0 + h * (yr + (0.035 if (i + k0) % 2 else -0.035))
            pts.append((xx, yy))
            if (i + k0) % 2 == 0 and 0 < i < n:
                pts.append((xx, yy - h * 0.06))
                pts.append((xx, yy))
                stations.append((xx, yy - h * 0.08))
        road = union(road, line(pts, mw(0.016, max(0.003, h * 0.03))))
    cv.over('#c0281e', R(road * xm) * 0.95)
    # little stations: a house with two towers
    st = []
    s_ = h * 0.09
    for (sx, sy) in stations[::2]:
        st += [[(sx - s_, sy), (sx - s_, sy - s_ * 1.4), (sx - s_ * 0.5, sy - s_ * 1.8), (sx - s_ * 0.5, sy - s_ * 0.6), (sx + s_ * 0.5, sy - s_ * 0.6),
                (sx + s_ * 0.5, sy - s_ * 1.8), (sx + s_, sy - s_ * 1.4), (sx + s_, sy)]]
    if st:
        sm2 = polys(st) * xm
        cv.over('#7a3a1e', R(sm2) * 0.95)
    # Rome on her throne in a medallion
    rx_, ry_ = x0 + L * rome, y0 + h * 0.52
    rr = h * 0.25
    cv.shape(R(ell(rx_, ry_, rr)), '#e8c860', bevel=rr * 0.2, gloss=0.4, shadow=0.2, outline=0.6, ow=mw(0.008, 0.003))
    cv.over('#f6ecd0', R(ell(rx_, ry_, rr * 0.72)))
    figm = union(poly([(rx_ - rr * 0.38, ry_ + rr * 0.55), (rx_ + rr * 0.38, ry_ + rr * 0.55), (rx_ + rr * 0.14, ry_ - rr * 0.18), (rx_ - rr * 0.14, ry_ - rr * 0.18)]),
                 ell(rx_, ry_ - rr * 0.32, rr * 0.15), line([(rx_ + rr * 0.15, ry_ - rr * 0.05), (rx_ + rr * 0.40, ry_ - rr * 0.55)], max(0.002, rr * 0.08)))
    cv.over('#b02a20', R(figm) * 0.95)
    # parchment edge wear and section joins
    cv.mul(R(np.clip(blur(base, mw(0.01, 0.005)) * -1 + 1, 0, 1)) * sm, 0.6)
    joins = Z()
    for k in range(1, 4):
        xx = x0 + L * k / 4
        joins = union(joins, rect(xx - 0.001, y0, xx + 0.001, y1))
    cv.mul(R(blur(joins, 0.002)) * sm, 0.25)
    if rollers:
        for xx in (x0, x1):
            rm = R(rrect(xx - h * 0.09, y0 - h * 0.16, xx + h * 0.09, y1 + h * 0.16, h * 0.06))
            cv.shape(rm, '#8a5a30', bevel=h * 0.07, depth=1.4, gloss=0.5, shadow=0.45, outline=0.65, ow=mw(0.009, 0.004))
            kn = R(union(ell(xx, y0 - h * 0.2, h * 0.1, h * 0.07), ell(xx, y1 + h * 0.2, h * 0.1, h * 0.07)))
            cv.shape(kn, '#c89a4a', bevel=h * 0.05, gloss=0.6, shadow=0.2, outline=0.6, ow=mw(0.008, 0.003))
    return sm


def seated(cv, x, seat_y, s, d=-1, cloak='#6a4a32', skin='#c89a74', hood='#5a3e2a', slump=0.08):
    """A tired traveller sitting, cloaked and hooded, seen in profile facing d."""
    ow = mw(0.009, 0.004)
    shin = blade([(x + d * s * 0.20, seat_y - s * 0.02), (x + d * s * 0.24, seat_y + s * 0.32)], s * 0.10, s * 0.08)
    cv.shape(shin, darken(cloak, 0.3), bevel=0.006, gloss=0.2, shadow=0.3, outline=0.6, ow=ow)
    cv.shape(ell(x + d * s * 0.27, seat_y + s * 0.33, s * 0.06, s * 0.03), '#3a2a1c', bevel=0.004, shadow=0, outline=0.5, ow=ow)
    thigh = blade([(x, seat_y - s * 0.05), (x + d * s * 0.22, seat_y - s * 0.04)], s * 0.14, s * 0.11)
    tor = poly([(x - d * s * 0.10, seat_y), (x + d * s * 0.10, seat_y), (x + d * (s * 0.10 + slump * s), seat_y - s * 0.42),
                (x + d * (-s * 0.07 + slump * s), seat_y - s * 0.44)])
    cv.shape(union(thigh, tor), cloak, bevel=s * 0.04, gloss=0.2, shadow=0.35, outline=0.6, ow=ow)
    hx, hy = x + d * (slump * s + s * 0.03), seat_y - s * 0.52
    cv.shape(ell(hx - d * s * 0.01, hy - s * 0.01, s * 0.10, s * 0.105), hood, bevel=s * 0.03, gloss=0.2, shadow=0, outline=0.6, ow=ow)
    cv.shape(ell(hx + d * s * 0.035, hy + s * 0.01, s * 0.05, s * 0.065), skin, bevel=s * 0.02, gloss=0.2, shadow=0, outline=0.4, ow=ow)
    arm = blade([(x + d * (slump * s + s * 0.02), seat_y - s * 0.36), (x + d * s * 0.18, seat_y - s * 0.12)], s * 0.08, s * 0.07)
    cv.shape(arm, darken(cloak, 0.08), bevel=0.005, gloss=0.2, shadow=0, outline=0.5, ow=ow)
    return (x + d * s * 0.2, seat_y - s * 0.12)


def bench_row(cv, y, s, col_coat, rng, x0=None, x1=None, step=None, dim=0.0, hairs=('#2a1e16', '#4a3424', '#8a8078', '#3a2a1a'),
              skin='#d8a888'):
    """A row of seated listeners seen from behind: shoulders in dark coats, heads."""
    x0 = XMIN - 0.05 if x0 is None else x0
    x1 = XMAX + 0.05 if x1 is None else x1
    step = step or s * 1.05
    sh, hd_ = [], []
    hd_bald = []
    x = x0 + (rng.random() * 0.5) * step
    while x < x1:
        xx = x + (rng.random() - 0.5) * step * 0.2
        sh.append((xx, y, s * 0.50, s * 0.36))
        (hd_bald if rng.random() < 0.25 else hd_).append((xx + (rng.random() - 0.5) * s * 0.06, y - s * 0.40, s * 0.17, s * 0.20))
        x += step
    shm = union(ells(sh), rects([(x0, y, x1, y + s * 1.2)]))
    cv.shape(shm, darken(col_coat, dim), bevel=s * 0.12, gloss=0.15, shadow=0.4, outline=0.6, ow=0.004)
    if hd_bald:
        cv.shape(ells(hd_bald), darken(skin, dim + 0.1), bevel=s * 0.08, gloss=0.35, shadow=0.2, outline=0.55, ow=0.004)
    if hd_:
        cv.shape(ells(hd_), darken(hairs[int(rng.integers(0, len(hairs)))], dim), bevel=s * 0.08, gloss=0.2, shadow=0.2, outline=0.55, ow=0.004)


def gas_lamp(cv, x, y, s):
    cv.glow(ell(x, y, s * 1.2), '#ffc870', s * 3.0, 0.7)
    cv.shape(line([(x - s * 1.2, y + s * 0.9), (x, y + s * 0.9), (x, y + s * 0.4)], s * 0.18), '#5a4a30', bevel=0, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(ell(x, y, s * 0.42, s * 0.5), '#fff2c8', bevel=s * 0.2, gloss=0.6, shadow=0, outline=0.4, ow=0.003)
    cv.add('#ffffff', ell(x, y, s * 0.2) * 0.8)


# ============================================================== technology emblems
def hz_tech_wayfinding():
    cv = Canvas(70301)
    hz = 0.40
    cv.fill(vgrad('#050c28', '#1e3468', 0.0, hz))
    starfield(cv, 22, 0.55, big=0)
    cv.over(vgrad('#14284e', '#0a1630', hz, 0.47), band(hz, 0.47))
    sx, sy = 0.50, 0.215
    cv.add('#c8dcff', rect(0.46, hz + 0.004, 0.54, 0.47, soft=4) * 0.35)
    sunstar(cv, sx, sy, 0.024, col='#ffffff', glow='#9fc4ff', spikes=4, slen=0.17, sw=0.013, halo=4.0, strength=1.1)
    sand = vgrad('#6e543a', '#3a2a1c', 0.46, 1.0)
    sm = band(0.465, 1.02)
    cv.over(np.clip(sand * (0.88 + 0.24 * noise(cv.rng, 30, 3))[..., None], 0, 1), sm)
    cv.add('#9fb8e0', rect(0.40, 0.47, 0.60, 0.55, soft=8) * 0.10)
    # the canoe in the middle of the ring
    cx, cy, rx, ry = 0.50, 0.70, 0.36, 0.175
    P = rotf(cx, cy + 0.015, 0)
    L = 0.40
    flt = polys([[P(-L * 0.34, -0.075), P(-L * 0.24, -0.09), P(L * 0.24, -0.09), P(L * 0.34, -0.075), P(L * 0.24, -0.062), P(-L * 0.24, -0.062)]])
    booms = lines([(P(-L * 0.12, 0.0), P(-L * 0.15, -0.08)), (P(L * 0.12, 0.0), P(L * 0.15, -0.08))], 0.016)
    cv.shape(booms, '#c09a62', bevel=0, shadow=0.3, outline=0.55, ow=0.008)
    cv.shape(flt, '#c08a52', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6, ow=0.009)
    hull = polys([[P(-L / 2, -0.012), P(-L * 0.32, -0.032), P(L * 0.32, -0.032), P(L / 2, -0.012), P(L * 0.32, 0.028), P(-L * 0.32, 0.028)]])
    cv.shape(hull, '#b05a30', bevel=0.02, gloss=0.45, shadow=0.45, outline=0.65, ow=0.009)
    cv.over('#4a2412', ell(cx, cy + 0.01, L * 0.27, 0.011) * 0.8)
    # the ring of cowries, far ones first
    n = 16
    pts = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        s = 0.030 * (1 + 0.28 * math.sin(a))
        deg = -math.degrees(math.atan2(ry * math.cos(a), -rx * math.sin(a)))
        pts.append((y, x, s, deg))
    for (y, x, s, deg) in sorted(pts):
        cowrie(cv, x, y, s, deg)
    return fin(cv, 'azure')


def hz_tech_geography():
    cv = Canvas(70302)
    cv.fill(rgrad(0.46, 0.40, 0.75, '#2a4c9a', '#0a1840', 1.0))
    fl = 0.76
    cv.over(np.clip(vgrad('#e8d49a', '#b89a5a', fl, 1.0) * (0.9 + 0.15 * noise(cv.rng, 20, 3))[..., None], 0, 1), band(fl, 1.02))
    cv.over('#0a1430', rect(XMIN, fl - 0.004, XMAX, fl + 0.006, soft=2) * 0.5)
    cx, cy, r = 0.44, 0.42, 0.235
    bx, by = cx, 0.835
    # the sharp shadow of the rod and of the globe on the floor
    sh = union(poly([(bx - 0.006, by), (bx + 0.012, by - 0.004), (0.98, 0.875), (0.98, 0.905)], soft=1.0),
               ell(1.0, 0.905, 0.12, 0.04, soft=1.0))
    cv.mul(sh, 0.55)
    cv.mul(ell(bx + 0.02, by + 0.008, 0.13, 0.03, soft=3), 0.4)
    rodc = '#8a5a26'
    cv.shape(rect(cx - 0.011, cy - r - 0.085, cx + 0.011, by), rodc, bevel=0.008, gloss=0.6, shadow=0.3, outline=0.65, ow=0.009)
    cv.shape(ell(bx, by, 0.12, 0.034), '#a8702e', bevel=0.014, gloss=0.6, shadow=0.35, outline=0.65, ow=0.009)
    cv.shape(rect(bx - 0.03, by - 0.06, bx + 0.03, by - 0.01), '#9a6428', bevel=0.012, gloss=0.5, shadow=0, outline=0.6, ow=0.009)
    # globe: bronze sea, the inhabited world as a band of parchment-yellow land
    n1, n2 = noise(cv.rng, 14, 3), noise(cv.rng, 10, 2)
    lm = np.clip((r * 0.17 - np.abs(YN - cy + r * 0.10 + (n1 - 0.5) * r * 0.30 + 0.06 * r * np.sin((XN - cx) / r * 4))) / (r * 0.025), 0, 1)
    lm *= np.clip((r * 0.66 - np.abs(XN - cx + r * 0.05 + (n2 - 0.5) * r * 0.25)) / (r * 0.03), 0, 1)
    col = full3('#b47a38') * (1 - lm[..., None]) + C('#f0d890') * lm[..., None]
    col = col * (0.92 + 0.14 * noise(cv.rng, 30, 2))[..., None]
    orb(cv, cx, cy, r, col, light=(-0.6, -0.6, 0.55), amb=0.22, gamma=0.75)
    disc = ell(cx, cy, r)
    eng = union(arc(cx, cy, r * 0.995, r * 0.22, 0, 180, 0.008), arc(cx, cy, r * 0.55, r, 270, 450, 0.008),
                arc(cx, cy - r * 0.5, r * 0.86, r * 0.18, 0, 180, 0.007))
    cv.over('#5a3410', eng * disc * 0.45)
    cv.add('#fff0c0', ell(cx - r * 0.38, cy - r * 0.42, r * 0.18, r * 0.12, soft=6) * 0.5)
    # meridian half-ring and pole caps
    cv.shape(arc(cx, cy, r + 0.03, r + 0.03, -95, 95, 0.024), '#c88a40', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.65, ow=0.009)
    cv.shape(ells([(cx, cy - r - 0.01, 0.022, 0.016), (cx, cy + r + 0.01, 0.022, 0.016)]), '#d8a050', bevel=0.01, gloss=0.6, shadow=0, outline=0.6, ow=0.008)
    cv.shape(ell(cx, cy - r - 0.09, 0.02), '#e0b060', bevel=0.01, gloss=0.7, shadow=0, outline=0.6, ow=0.008)
    return fin(cv, 'azure')


def hz_tech_pilgrimage():
    cv = Canvas(70303)
    K.parchment(cv, '#d8b070')
    cv.add('#fff4d8', rgrad(0.5, 0.35, 0.5, '#ffffff', '#000000')[..., 0] * 0.15)
    # staff
    a, b = (0.39, 0.95), (0.585, 0.10)
    cv.shape(blade([a, b], 0.042, 0.036), '#7a4a26', bevel=0.016, gloss=0.35, shadow=0.45, outline=0.65)
    cv.shape(ell(b[0] - 0.004, b[1] + 0.005, 0.032), '#8a5a30', bevel=0.016, gloss=0.4, shadow=0.2, outline=0.65)
    cv.over('#4a2a14', lines([((0.43, 0.77), (0.47, 0.78)), ((0.44, 0.73), (0.475, 0.74))], 0.01) * 0.5)
    # gourd tied with a cord on the right
    cv.shape(line([(0.535, 0.33), (0.60, 0.36), (0.655, 0.40)], 0.012), '#5a3a1a', bevel=0, shadow=0.2, outline=0.4, ow=0.006)
    g = union(ell(0.665, 0.455, 0.05, 0.055), ell(0.68, 0.60, 0.095, 0.105))
    cv.shape(g, '#c88838', bevel=0.04, depth=1.3, gloss=0.45, shadow=0.45, outline=0.65)
    cv.shape(rect(0.655, 0.385, 0.675, 0.41), '#6a4a2a', bevel=0.005, shadow=0, outline=0.5, ow=0.007)
    cv.over('#5a3a1a', ring(0.668, 0.505, 0.04, 0.012, 0.01) * 0.7)
    # the scallop shell hanging from the top
    cv.shape(line([(0.565, 0.15), (0.47, 0.17), (0.37, 0.215)], 0.012), '#5a3a1a', bevel=0, shadow=0.2, outline=0.4, ow=0.006)
    scallop(cv, 0.32, 0.40, 0.195, ang=12, col='#f8f2e6', groove='#a89070', sh=0.5)
    return fin(cv, 'azure')


def hz_tech_map_projection():
    cv = Canvas(70304)
    K.interior(cv, '#2a1c12', '#6a4a30', 0.5, 0.45)
    x0, y0, x1, y1 = 0.13, 0.13, 0.87, 0.87
    ch = rect(x0, y0, x1, y1)
    cv.shape(ch, vgrad('#f6ead0', '#e4d0a4', y0, y1), bevel=0.012, gloss=0.1, shadow=0.55, outline=0.6)
    texture(cv, ch, 14, 0.12)
    ink = '#2a2018'
    border = sub(rect(x0 + 0.025, y0 + 0.025, x1 - 0.025, y1 - 0.025), rect(x0 + 0.037, y0 + 0.037, x1 - 0.037, y1 - 0.037))
    cv.over(ink, border * 0.85)
    gx0, gy0, gx1, gy1 = x0 + 0.037, y0 + 0.037, x1 - 0.037, y1 - 0.037
    merc = [math.log(math.tan(math.pi / 4 + math.radians(p) / 2)) for p in (0, 15, 30, 45, 60, 72)]
    ys = [gy1 - (gy1 - gy0) * m / merc[-1] for m in merc]
    gl = [((gx0 + (gx1 - gx0) * i / 6, gy0), (gx0 + (gx1 - gx0) * i / 6, gy1)) for i in range(1, 6)]
    gl += [((gx0, y), (gx1, y)) for y in ys[1:-1]]
    cv.over(ink, lines(gl, 0.011) * 0.75)
    # the straight rhumb line, corner to corner
    a, b = (0.22, 0.78), (0.82, 0.18)
    cv.shape(line([a, b], 0.036), '#c42a20', bevel=0.008, gloss=0.3, shadow=0.15, outline=0.55, ow=0.008)
    compass_rose(cv, a[0], a[1], 0.10)
    return fin(cv, 'azure')


def hz_tech_geodesy():
    cv = Canvas(70305)
    cv.fill(vgrad('#4f8ed6', '#d6eaf6', 0.0, 0.92))
    K.hills(cv, 0.84, '#8aa6b8', 0.02)
    cv.over(vgrad('#7a9a5a', '#4a6a3a', 0.88, 1.0), band(0.885, 1.02))
    # faint triangle of sight lines behind
    tri = [(0.14, 0.24), (0.88, 0.16), (0.80, 0.70)]
    cv.add('#ffffff', lines([tri + [tri[0]]], 0.010) * 0.45)
    for (x, y) in tri:
        cv.add('#ffffff', ell(x, y, 0.018) * 0.7)
    tripod(cv, 0.50, 0.565, 0.93, 0.25)
    theodolite(cv, 0.50, 0.50, 1.10, brass='#dcae4a')
    return fin(cv, 'azure')


def hz_tech_satellite_navigation():
    cv = Canvas(70306)
    cv.fill(vgrad('#071430', '#1c3a6c', 0.0, 0.8))
    starfield(cv, 18, 0.5, big=0)
    globe(cv, 0.5, 1.33, 0.64, '#2a6cc0', land='#4f9a48', cloud='#ffffff', atmo='#7fc0ff', light=(-0.35, -0.8), scale=3.0, thr=0.5)
    px, py = 0.62, 0.705
    hx, hy, hr = px, py - 0.13, 0.068
    sx, sy = 0.38, 0.27
    bm = lines([((sx - 0.03, sy + 0.04), (hx - 0.02, hy - 0.05)), ((sx, sy + 0.05), (hx, hy - 0.06)), ((sx + 0.03, sy + 0.04), (hx + 0.02, hy - 0.05))], 0.011)
    cv.glow(bm, '#7fe8ff', 0.02, 0.8)
    cv.add('#d8fbff', bm * 0.85)
    K.satellite(cv, sx, sy, s=0.66, ang=-12, body='#e0b850', panel='#2a4fb3')
    cv.mul(blur(ell(px + 0.01, py + 0.004, 0.04, 0.012), 0.006), 0.6)
    pin = union(ell(hx, hy, hr), poly([(hx - hr * 0.86, hy + hr * 0.5), (px, py), (hx + hr * 0.86, hy + hr * 0.5)]))
    cv.shape(pin, '#e0322a', bevel=0.03, depth=1.3, gloss=0.6, shadow=0.4, outline=0.7)
    cv.shape(ell(hx, hy, hr * 0.38), '#ffffff', bevel=0.01, gloss=0.3, shadow=0, outline=0.5, ow=0.007)
    return fin(cv, 'azure')


def hz_tech_pulsar_navigation():
    cv = Canvas(70307)
    K.space(cv, '#140a30', neb='#4a2a8a', nstars=40)
    px, py = 0.44, 0.31
    th = math.radians(-24)
    ux, uy = math.cos(th), math.sin(th)
    vx, vy = XN - px, YN - py
    along = vx * ux + vy * uy
    perp = np.abs(vx * uy - vy * ux)
    cone = np.clip(((0.006 + np.abs(along) * 0.13) - perp) / 0.006, 0, 1) * np.clip(1 - np.abs(along) / 0.62, 0, 1) ** 0.8
    cv.add('#a070ff', blur(cone, 0.02) * 0.8)
    cv.add('#e8dcff', cone * 0.85)
    sunstar(cv, px, py, 0.022, col='#ffffff', glow='#c8a8ff', spikes=0, halo=4.5, strength=1.2)
    # the small spacecraft and the crosshair on it
    cx, cy = 0.66, 0.69
    cv.shape(rect(cx - 0.16, cy - 0.022, cx + 0.16, cy + 0.022), '#3a4a9a', bevel=0.008, gloss=0.6, shadow=0, outline=0.6, ow=0.008)
    cv.over('#8a9ad8', lines([((cx + u, cy - 0.022), (cx + u, cy + 0.022)) for u in (-0.12, -0.08, 0.08, 0.12)], 0.006) * 0.7)
    cv.shape(rrect(cx - 0.045, cy - 0.045, cx + 0.045, cy + 0.045, 0.01), '#e8c050', bevel=0.016, gloss=0.6, shadow=0, outline=0.65)
    cv.shape(ell(cx - 0.012, cy - 0.06, 0.035, 0.016), '#f2f2f6', bevel=0.008, gloss=0.5, shadow=0, outline=0.55, ow=0.008)
    ch = union(ring(cx, cy, 0.135, 0.135, 0.016),
               lines([((cx - 0.20, cy), (cx - 0.075, cy)), ((cx + 0.075, cy), (cx + 0.20, cy)),
                      ((cx, cy - 0.20), (cx, cy - 0.075)), ((cx, cy + 0.075), (cx, cy + 0.20))], 0.016))
    cv.glow(ch, '#ffffff', 0.01, 0.4)
    cv.over('#f4f0ff', ch * 0.95)
    return fin(cv, 'azure')


# ============================================================== ordinary buildings
def hz_wayfinders_lodge():
    cv = Canvas(70311)
    cv.fill(vgrad('#3a88d0', '#c8ecf6', 0.0, 0.50))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.4 * (YN < 0.45))
    cv.over(vgrad('#3cc8c8', '#1a8ab0', 0.50, 0.64), band(0.50, 0.64))
    cv.add('#ffffff', np.clip((np.sin(YN * 260 + noise(cv.rng, 30, 2) * 6) - 0.8) * 3, 0, 1) * band(0.52, 0.63) * 0.3)
    beach = band(0.615, 1.02)
    cv.over(np.clip(vgrad('#f6f0dc', '#dccca4', 0.61, 1.0) * (0.94 + 0.1 * noise(cv.rng, 25, 2))[..., None], 0, 1), beach)
    palm(cv, 0.15, 0.66, 0.42, lean=0.10)
    palm(cv, 0.86, 0.64, 0.46, lean=-0.12)
    # long canoe house: posts, deep shade, the canoe inside, big thatched roof
    x0, x1, eave, base = 0.16, 0.84, 0.56, 0.80
    cv.over('#2a1e14', poly([(x0 + 0.02, eave), (x1 - 0.02, eave), (x1 - 0.02, base), (x0 + 0.02, base)]) * 0.85)
    cv.add('#f6e2b0', rect(x0, base - 0.05, x1, base, soft=6) * 0.25)
    cv.add('#ffe0a0', rect(x0 + 0.04, 0.60, x1 - 0.04, 0.78, soft=10) * 0.12)
    voyaging_canoe(cv, 0.50, 0.775, 0.58, d=1, sail=False, hull='#b0703c')
    posts = rects([(x - 0.012, eave - 0.01, x + 0.012, base + 0.01) for x in np.linspace(x0 + 0.03, x1 - 0.03, 5)])
    cv.shape(posts, '#7a5432', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6)
    roof = poly([(x0 - 0.06, eave + 0.02), (x1 + 0.06, eave + 0.02), (0.74, 0.24), (0.26, 0.24)])
    cv.shape(roof, vgrad('#e8c068', '#b8883a', 0.24, 0.6), bevel=0.03, gloss=0.15, shadow=0.45, outline=0.65)
    st = np.clip((np.sin(XN * 150 + noise(cv.rng, 20, 2) * 5) - 0.2) * 1.5, 0, 1)
    cv.mul(roof * st, 0.18)
    cv.mul(roof * band(eave - 0.02, eave + 0.03), 0.3)
    cv.shape(line([(0.25, 0.24), (0.75, 0.24)], 0.02), '#8a6430', bevel=0.006, shadow=0, outline=0.5)
    # ring of stones in front
    st_ = []
    for i in range(12):
        a = 2 * math.pi * i / 12
        st_.append((0.50 + 0.20 * math.cos(a), 0.895 + 0.045 * math.sin(a), 0.022 * (1 + 0.2 * math.sin(a)), 0.016 * (1 + 0.2 * math.sin(a))))
    cv.shape(ells(st_), '#7a7a80', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    return fin(cv, 'bronze')


def hz_geographers_school():
    cv = Canvas(70312)
    cv.fill(vgrad('#3a2618', '#5a3c26', 0.0, 0.55))
    # pigeonholes of rolled scrolls
    cells = []
    ends = []
    rng = cv.rng
    for i in range(5):
        for j in range(3):
            x0 = 0.06 + i * 0.18
            y0 = 0.07 + j * 0.15
            cells.append((x0 + 0.012, y0 + 0.012, x0 + 0.168, y0 + 0.138))
            for k in range(3):
                ends.append((x0 + 0.045 + k * 0.045 + (rng.random() - 0.5) * 0.01, y0 + 0.105 - (k % 2) * 0.04, 0.024, 0.024))
    cv.over('#160c06', rects(cells) * 0.9)
    em = ells(ends)
    cv.shape(em, '#ecdcb0', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.6, ow=0.008)
    cv.over('#8a6a3a', ells([(x, y, r * 0.35, r * 0.35) for (x, y, r, _) in ends]) * 0.8)
    # stone table
    top = poly([(XMIN - 0.1, 0.53), (XMAX + 0.1, 0.53), (XMAX + 0.1, 0.93), (XMIN - 0.1, 0.93)])
    cv.shape(top, vgrad('#c4b498', '#9a8a70', 0.53, 0.93), bevel=0.01, gloss=0.2, shadow=0.5, outline=0.6)
    texture(cv, top, 20, 0.15)
    cv.shape(band(0.93, 1.02), '#6a5e4c', bevel=0.008, shadow=0, outline=0.5)
    # the scroll map
    mp = poly([(0.15, 0.58), (0.79, 0.565), (0.86, 0.885), (0.10, 0.90)])
    cv.shape(mp, vgrad('#f4e6c4', '#e0cc9c', 0.56, 0.9), bevel=0.008, gloss=0.1, shadow=0.5, outline=0.6)
    for (p, q) in (((0.15, 0.58), (0.10, 0.90)), ((0.79, 0.565), (0.86, 0.885))):
        cv.shape(line([p, q], 0.045), '#e8d6a8', bevel=0.02, depth=1.4, gloss=0.3, shadow=0.3, outline=0.6)
    n1 = noise(rng, 12, 3)
    land = np.clip((1.0 - (((XN - 0.47) / 0.27) ** 2 + ((YN - 0.73) / 0.105) ** 2) + (n1 - 0.5) * 0.7) * 8, 0, 1) * mp
    cv.over('#d89a62', land * 0.75)
    medsea = np.clip((1.0 - (((XN - 0.45) / 0.15) ** 2 + ((YN - 0.725) / 0.028) ** 2) + (n1 - 0.5) * 0.5) * 8, 0, 1) * land
    cv.over('#7aa8b0', medsea * 0.9)
    edge = np.clip(blur(land, 0.004) * 2 - land * 1.0, 0, 1) * mp
    cv.over('#5a3420', np.clip(edge * 2.0, 0, 1) * 0.7)
    dividers(cv, (0.56, 0.62), (0.40, 0.84), (0.54, 0.88), 0.036)
    # oil lamp holding down the far corner
    oil_lamp(cv, 0.70, 0.56, 0.17, col='#b8643a')
    cv.add('#ffd080', rgrad(0.82, 0.48, 0.6, '#ffffff', '#000000')[..., 0] * 0.18)
    return fin(cv, 'bronze')


def hz_mansio():
    cv = Canvas(70313)
    K.sky(cv, 'day', ground='#8a9a52', horizon=0.80, clouds=0.3)
    K.hills(cv, 0.70, '#7a9a6a', 0.03)
    cv.over(vgrad('#9aa84f', '#7a8a3a', 0.70, 0.82), band(0.74, 0.84))
    # building
    wall = rect(0.17, 0.38, 0.85, 0.78)
    cv.shape(wall, vgrad('#ecc07a', '#c8944e', 0.38, 0.78), bevel=0.012, gloss=0.15, shadow=0.45, outline=0.65)
    texture(cv, wall, 18, 0.15)
    cv.over('#a8784a', rect(0.17, 0.555, 0.85, 0.57) * 0.8)
    wins = rects([(x - 0.025, 0.43, x + 0.025, 0.51) for x in (0.25, 0.38, 0.64, 0.77)] + [(x - 0.02, 0.62, x + 0.02, 0.69) for x in (0.27, 0.75)])
    cv.shape(wins, '#3a2416', bevel=0.006, depth=-1, gloss=0, shadow=0, outline=0.5)
    # arched gate with the courtyard seen through it
    gate = union(rect(0.42, 0.62, 0.58, 0.78), ell(0.50, 0.62, 0.08, 0.075))
    cv.over(vgrad('#f4dca8', '#d8c08a', 0.56, 0.78), gate)
    cv.shape(rects([(0.455, 0.62, 0.47, 0.73), (0.53, 0.62, 0.545, 0.73)]), '#f6f0e4', bevel=0.004, shadow=0, outline=0.5, ow=0.006)
    cv.over('#b8a070', gate * band(0.73, 0.78) * 0.9)
    arch_r = sub(ell(0.50, 0.62, 0.095, 0.09), ell(0.50, 0.62, 0.08, 0.075)) * (YN < 0.62)
    cv.shape(arch_r, '#f2e6cc', bevel=0.006, gloss=0.2, shadow=0, outline=0.5, ow=0.007)
    roof = poly([(0.12, 0.395), (0.90, 0.395), (0.80, 0.29), (0.22, 0.29)])
    cv.shape(roof, vgrad('#d0603a', '#9a3a20', 0.29, 0.4), bevel=0.02, gloss=0.3, shadow=0.45, outline=0.65)
    cv.mul(roof * np.clip((np.sin(XN * 170) - 0.5) * 3, 0, 1), 0.3)
    # paved road
    road = band(0.82, 0.98)
    paving(cv, road, '#a8a49a', cv.rng, scale=38)
    cv.shape(band(0.815, 0.83), '#7a7468', bevel=0.004, shadow=0, outline=0.4)
    # milestone
    ms = union(rect(0.80, 0.63, 0.86, 0.86), ell(0.83, 0.63, 0.03, 0.012))
    cv.shape(ms, '#e2dccc', bevel=0.02, depth=1.4, gloss=0.35, shadow=0.45, outline=0.7)
    cv.shape(rect(0.785, 0.85, 0.875, 0.885), '#b8b0a0', bevel=0.008, shadow=0.3, outline=0.6)
    cv.over('#8a8274', lines([((0.81, 0.69), (0.85, 0.69)), ((0.81, 0.715), (0.85, 0.715))], 0.008) * 0.6)
    # horse tethered at the gate
    P = horse(cv, 0.255, 0.885, 0.34, d=1, col='#8a5228')
    cv.over('#3a2414', line([P(0.60, -0.76), (0.42, 0.70)], 0.008) * 0.85)
    return fin(cv, 'bronze')


def hz_pilgrim_hospice():
    cv = Canvas(70314)
    cv.fill(vgrad('#121a44', '#5a6a9e', 0.0, 0.86))
    starfield(cv, 20, 0.6, big=0, mask=(YN < 0.3).astype(np.float32))
    K.hills(cv, 0.80, '#2a3448', 0.03)
    cv.over(vgrad('#4a4a3e', '#2a2a22', 0.86, 1.0), band(0.86, 1.02))
    # stone front with a gable
    front = poly([(0.12, 0.87), (0.12, 0.44), (0.50, 0.21), (0.88, 0.44), (0.88, 0.87)])
    cv.shape(front, vgrad('#b4a894', '#8a7e6a', 0.2, 0.87), bevel=0.012, gloss=0.15, shadow=0.45, outline=0.65)
    bricks(cv, front, row=0.045, a=0.25)
    texture(cv, front, 16, 0.15)
    cv.mul(front * np.clip((XN - 0.5) * 1.2, 0, 1), 0.35)
    cv.shape(line([(0.07, 0.465), (0.50, 0.19), (0.93, 0.465)], 0.05), '#3e4252', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.65)
    # lit round-arched doorway
    dx0, dx1, dt, db = 0.40, 0.60, 0.62, 0.87
    door = union(rect(dx0, dt, dx1, db), ell(0.50, dt, 0.10, 0.10))
    cv.over(vgrad('#ffd27a', '#c86a2a', 0.52, 0.87), door)
    cv.add('#fff0b0', ell(0.50, 0.80, 0.08, 0.06, soft=8) * 0.5)
    cv.shape(sub(ell(0.50, dt, 0.125, 0.125), ell(0.50, dt, 0.10, 0.10)) * (YN < dt), '#c8bca4', bevel=0.008, gloss=0.2, shadow=0, outline=0.6)
    cv.add('#ffb860', poly([(dx0, db), (dx1, db), (0.70, 1.0), (0.30, 1.0)], soft=6) * 0.35)
    # window with a little light
    cv.over('#ffcf70', union(rect(0.22, 0.56, 0.29, 0.66), ell(0.255, 0.56, 0.035, 0.035)) * 0.9)
    # lantern above the door
    lx, ly = 0.50, 0.43
    cv.shape(line([(lx, 0.36), (lx, ly - 0.04)], 0.012), '#2a2420', bevel=0, shadow=0.2, outline=0.4)
    cv.glow(ell(lx, ly, 0.05), '#ffc050', 0.08, 1.0)
    cv.shape(poly([(lx - 0.035, ly - 0.035), (lx + 0.035, ly - 0.035), (lx + 0.028, ly + 0.04), (lx - 0.028, ly + 0.04)]), '#ffe090',
             bevel=0.01, gloss=0.6, shadow=0, outline=0.7)
    cv.shape(poly([(lx - 0.045, ly - 0.035), (lx, ly - 0.07), (lx + 0.045, ly - 0.035)]), '#2a2420', bevel=0.006, shadow=0, outline=0.6)
    # bench and the traveller resting with his staff
    cv.shape(rect(0.64, 0.775, 0.87, 0.795), '#7a5432', bevel=0.006, gloss=0.2, shadow=0.4, outline=0.6)
    cv.shape(rects([(0.66, 0.79, 0.675, 0.87), (0.84, 0.79, 0.855, 0.87)]), '#5a3a20', bevel=0.004, shadow=0.3, outline=0.6)
    hand = seated(cv, 0.77, 0.775, 0.26, d=-1, cloak='#6a5038', hood='#5a4030', slump=0.07)
    cv.shape(line([(0.69, 0.88), (0.66, 0.50)], 0.016), '#9a6a3a', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.6)
    cv.shape(ell(hand[0] - 0.01, hand[1], 0.016), '#c89a74', bevel=0.004, shadow=0, outline=0.4)
    return fin(cv, 'bronze')


def hz_pilgrim_badge_workshop():
    cv = Canvas(70315)
    K.interior(cv, '#2a1a10', '#7a5a3a', 0.45, 0.5)
    wood = np.clip((np.sin(YN * 70 + noise(cv.rng, 6, 3) * 7) + 1) * 0.5, 0, 1)
    cv.img = np.clip(cv.img * (0.85 + 0.2 * wood[..., None]), 0, 1)
    # red cloth
    cl = rot(rrect(0.08, 0.40, 0.64, 0.93, 0.03), 7, 0.36, 0.66)
    cv.shape(cl, vgrad('#c03a2c', '#7a1a14', 0.4, 0.93), bevel=0.03, gloss=0.15, shadow=0.45, outline=0.6)
    cv.mul(cl * np.clip((np.sin(XN * 30 + YN * 12) - 0.6) * 2, 0, 1), 0.25)
    # the two halves of the stone mould
    for (bx0, by0, bx1, by1, ang, cav) in ((0.58, 0.14, 0.92, 0.50, -6, True), (0.62, 0.55, 0.93, 0.88, 4, False)):
        bm = rot(rrect(bx0, by0, bx1, by1, 0.025), ang, (bx0 + bx1) / 2, (by0 + by1) / 2)
        cv.shape(bm, '#d8c49a' if cav else '#c8b48a', bevel=0.03, gloss=0.2, shadow=0.5, outline=0.65)
        texture(cv, bm, 26, 0.2)
        if cav:
            cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2 + 0.02
            old = cv.LIGHT
            cv.LIGHT = (0.55, 0.70)
            scallop(cv, cx, cy, 0.10, ang=-6, col='#9a8458', groove='#5a4a30', sh=0, depth=1.0, ol=0.4)
            cv.LIGHT = old
            cv.shape(rot(rect(cx - 0.012, by0 - 0.0, cx + 0.012, cy - 0.07), -6, cx, cy), '#8a7448', bevel=0.006, depth=-1, shadow=0, outline=0.4)
        else:
            cv.over('#8a7650', ells([(bx0 + 0.05, by0 + 0.05, 0.012, 0.012), (bx1 - 0.05, by1 - 0.05, 0.012, 0.012)]) * 0.9)
    # pin behind the badge
    cv.shape(blade([(0.14, 0.54), (0.62, 0.50)], 0.016, 0.004), '#c8ccd2', bevel=0.004, gloss=0.6, shadow=0.35, outline=0.6)
    scallop(cv, 0.37, 0.62, 0.215, ang=-8, col='#aeb2b8', groove='#4a4e56', sh=0.55)
    cv.add('#ffffff', ell(0.30, 0.56, 0.06, 0.03, soft=6) * 0.35)
    return fin(cv, 'bronze')


def hz_chart_house():
    cv = Canvas(70316)
    wall = vgrad('#6a4428', '#3a2414', 0.0, 0.5)
    cv.fill(wall)
    pan = np.clip((np.abs(np.sin(XN * math.pi / 0.18)) < 0.06).astype(np.float32), 0, 1)
    cv.mul(blur(pan, 0.002) * (YN < 0.5), 0.35)
    # porthole to the sea
    px, py, pr = 0.70, 0.235, 0.125
    view = ell(px, py, pr)
    cv.over(vgrad('#9fd0ea', '#d8f0f6', py - pr, py + 0.01), view)
    cv.over(vgrad('#2a9a8a', '#14605a', py + 0.01, py + pr), view * (YN > py + 0.01))
    cv.add('#ffffff', view * np.clip((np.sin(YN * 300 + noise(cv.rng, 30, 2) * 6) - 0.75) * 3, 0, 1) * (YN > py + 0.015) * 0.4)
    cv.add('#ffffff', ell(px - 0.04, py - 0.05, 0.05, 0.03, soft=6) * view * 0.35)
    cv.shape(ring(px, py, pr + 0.012, pr + 0.012, 0.03), '#d8a848', bevel=0.014, gloss=0.7, shadow=0.45, outline=0.65)
    cv.shape(ells([(px + (pr + 0.012) * math.cos(a), py + (pr + 0.012) * math.sin(a), 0.008, 0.008) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]),
             '#f0d070', bevel=0.004, gloss=0.6, shadow=0, outline=0.5, ow=0.006)
    # sloping chart table
    tb = poly([(XMIN - 0.1, 0.44), (XMAX + 0.1, 0.44), (XMAX + 0.1, 1.02), (XMIN - 0.1, 1.02)])
    cv.shape(tb, vgrad('#7a4a24', '#4a2a14', 0.44, 1.0), bevel=0.012, gloss=0.3, shadow=0.5, outline=0.6)
    q = [(0.11, 0.49), (0.89, 0.49), (0.97, 0.97), (0.03, 0.97)]
    ch = poly(q)
    cv.shape(ch, vgrad('#ecdcb4', '#f8eed4', 0.49, 0.97), bevel=0.006, gloss=0.1, shadow=0.4, outline=0.55)
    ink = '#4a5a50'
    gl = []
    for i in range(1, 7):
        t = i / 7
        gl.append(((0.11 + 0.78 * t, 0.49), (0.03 + 0.94 * t, 0.97)))
    for yy in (0.555, 0.64, 0.745, 0.865):
        f = (yy - 0.49) / 0.48
        gl.append(((0.11 - 0.08 * f, yy), (0.89 + 0.08 * f, yy)))
    cv.over(ink, lines(gl, 0.008) * ch * 0.6)
    cv.over('#4a4a4a', line([(0.14, 0.92), (0.84, 0.53)], 0.010) * 0.8)
    # parallel rule
    pr_ = rot(union(rect(0.07, 0.80, 0.42, 0.835), rect(0.09, 0.875, 0.44, 0.91)), 18, 0.25, 0.85)
    cv.shape(pr_, '#22201e', bevel=0.01, gloss=0.5, shadow=0.45, outline=0.6)
    cv.shape(rot(rects([(0.14, 0.82, 0.155, 0.895), (0.34, 0.82, 0.355, 0.895)]), 18, 0.25, 0.85), '#d8a848', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    dividers(cv, (0.57, 0.55), (0.44, 0.86), (0.70, 0.84), 0.042)
    return fin(cv, 'bronze')


def hz_trigonometrical_survey_office():
    cv = Canvas(70317)
    K.sky(cv, 'day', horizon=0.74, clouds=0.45)
    K.hills(cv, 0.68, '#8aa4b4', 0.03)
    K.hills(cv, 0.74, '#6a8a6a', 0.03)
    hill = ell(0.48, 1.25, 0.95, 0.47)
    cv.shape(hill, vgrad('#7ab05a', '#3a6a2a', 0.78, 1.0), bevel=0.02, gloss=0.1, shadow=0.3, outline=0.4)
    texture(cv, hill, 30, 0.2)
    # concrete triangulation pillar
    fr = poly([(0.395, 0.84), (0.585, 0.84), (0.565, 0.43), (0.415, 0.43)])
    sd = poly([(0.585, 0.84), (0.645, 0.815), (0.62, 0.42), (0.565, 0.43)])
    cv.shape(fr, vgrad('#fbfaf4', '#d8d6cc', 0.43, 0.84), bevel=0.012, gloss=0.25, shadow=0.45, outline=0.65)
    cv.shape(sd, vgrad('#c4c4bc', '#9a9a92', 0.43, 0.84), bevel=0.008, gloss=0.15, shadow=0, outline=0.6)
    cv.shape(poly([(0.40, 0.43), (0.575, 0.43), (0.635, 0.41), (0.46, 0.405)]), '#e8e8e0', bevel=0.006, gloss=0.2, shadow=0, outline=0.6)
    texture(cv, union(fr, sd), 34, 0.12)
    cv.shape(rect(0.465, 0.66, 0.515, 0.70), '#4a5a3a', bevel=0.004, depth=-1, shadow=0, outline=0.5)
    theodolite(cv, 0.505, 0.385, 0.62, brass='#e0b04c')
    # ranging pole with a pennant
    x = 0.80
    pole = rect(x - 0.012, 0.22, x + 0.012, 0.87)
    cv.shape(pole, '#f4f0ea', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.65)
    cv.over('#d42a22', pole * (np.mod((YN - 0.22) / 0.13, 1.0) < 0.5))
    cv.shape(poly([(x + 0.012, 0.22), (x + 0.13, 0.25), (x + 0.012, 0.29)]), '#e03a2a', bevel=0.006, gloss=0.3, shadow=0.25, outline=0.6)
    return fin(cv, 'bronze')


def hz_satellite_reference_station():
    cv = Canvas(70318)
    cv.fill(vgrad('#2f74c8', '#c4e2f4', 0.0, 0.78))
    # signal arcs from the sky
    sx, sy = 1.02, -0.06
    arcs = union(*[arc(sx, sy, r, r, 112, 168, 0.012) for r in (0.30, 0.40, 0.50)])
    cv.glow(arcs, '#ffffff', 0.01, 0.5)
    cv.add('#ffffff', arcs * 0.85)
    # roof and parapet
    cv.over(vgrad('#a4a6a2', '#7a7c78', 0.78, 1.0), band(0.78, 1.02))
    cv.shape(band(0.765, 0.80), '#c8c8c2', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.6)
    # equipment cabinet
    cab = rect(0.14, 0.50, 0.44, 0.79)
    cv.shape(cab, vgrad('#c4c8cc', '#8a9096', 0.5, 0.79), bevel=0.014, gloss=0.3, shadow=0.5, outline=0.65)
    cv.over('#5a6066', lines([((0.18, y), (0.30, y)) for y in (0.56, 0.59, 0.62)], 0.008) * 0.8)
    cv.over('#4a5056', rect(0.29, 0.52, 0.292, 0.77) * 0.6)
    cv.add('#7fff9a', ell(0.39, 0.55, 0.012) * 0.9)
    cv.shape(line([(0.44, 0.70), (0.585, 0.70)], 0.014), '#3a3e44', bevel=0, shadow=0.2, outline=0.4)
    # steel mast with its white antenna dome
    mx = 0.60
    cv.shape(rect(mx - 0.018, 0.36, mx + 0.018, 0.79), '#9aa4ae', bevel=0.01, gloss=0.6, shadow=0.45, outline=0.65)
    cv.shape(rect(mx - 0.05, 0.775, mx + 0.05, 0.795), '#6a7078', bevel=0.004, shadow=0.2, outline=0.5)
    cv.shape(rect(mx - 0.13, 0.33, mx + 0.13, 0.365), '#a8b0b8', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.65)
    dome = ell(mx, 0.335, 0.15, 0.14) * (YN < 0.335)
    cv.shape(dome, '#f8f8f6', bevel=0.06, depth=1.3, gloss=0.5, shadow=0.35, outline=0.65)
    return fin(cv, 'steel')


def hz_pulsar_timing_station():
    cv = Canvas(70319)
    K.space(cv, '#070614', neb='#2a1a4a', nstars=45)
    # the pulsar in the top-right corner
    px, py = 0.80, 0.21
    th = math.radians(-58)
    ux, uy = math.cos(th), math.sin(th)
    vx, vy = XN - px, YN - py
    along = vx * ux + vy * uy
    perp = np.abs(vx * uy - vy * ux)
    cone = np.clip(((0.004 + np.abs(along) * 0.10) - perp) / 0.005, 0, 1) * np.clip(1 - np.abs(along) / 0.35, 0, 1)
    cv.add('#a070ff', blur(cone, 0.015) * 0.8)
    cv.add('#e0d0ff', cone * 0.8)
    sunstar(cv, px, py, 0.016, col='#ffffff', glow='#c8a8ff', spikes=0, halo=4, strength=1.1)
    # gimbal base
    cv.shape(poly([(0.24, 0.92), (0.50, 0.92), (0.46, 0.80), (0.28, 0.80)]), '#8a8e96', bevel=0.014, gloss=0.4, shadow=0.4, outline=0.65)
    # the telescope: a cylinder of X-ray concentrators pointed up-right
    ang = 40.0
    a = math.radians(ang)
    ax, ay = math.cos(a), -math.sin(a)
    c0 = (0.36, 0.64)
    Lb = 0.30
    c1 = (c0[0] + ax * Lb, c0[1] + ay * Lb)
    R_ = 0.20
    nx_, ny_ = -ay, ax
    body = polys([[(c0[0] + nx_ * R_, c0[1] + ny_ * R_), (c1[0] + nx_ * R_, c1[1] + ny_ * R_), (c1[0] - nx_ * R_, c1[1] - ny_ * R_), (c0[0] - nx_ * R_, c0[1] - ny_ * R_)]])
    back = rot(ell(c0[0], c0[1], R_ * 0.42, R_), ang, c0[0], c0[1])
    cv.shape(union(body, back), agrad('#f0c860', '#9a7020', 45), bevel=0.05, depth=1.2, gloss=0.6, shadow=0.3, outline=0.7)
    cv.mul(union(body, back) * np.clip(np.sin(((XN - c0[0]) * ax + (YN - c0[1]) * ay) * 120) - 0.6, 0, 1), 0.3)
    face = rot(ell(c1[0], c1[1], R_ * 0.42, R_), ang, c1[0], c1[1])
    cv.shape(face, '#e8eaee', bevel=0.02, gloss=0.4, shadow=0, outline=0.7)
    tubes = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            u = (i + (j % 2) * 0.5) * 0.27
            v = j * 0.27 * 0.866
            if u * u + v * v > 0.92:
                continue
            lx, ly = v * R_ * 0.42, u * R_
            tubes.append((c1[0] + lx * ax + ly * nx_, c1[1] + lx * ay + ly * ny_))
    rr = 0.026
    cv.over('#2a2a3a', ells([(x, y, rr * 0.55, rr) for (x, y) in tubes]) * face * 0.85)
    cv.add('#c8a0ff', ells([(x, y, rr * 0.3, rr * 0.55) for (x, y) in tubes]) * face * 0.3)
    # gimbal fork
    fork = lines([((0.37, 0.81), (c0[0] + ax * Lb * 0.45 + nx_ * R_ * 1.05, c0[1] + ay * Lb * 0.45 + ny_ * R_ * 1.05))], 0.04)
    cv.shape(fork, '#a4a8b0', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.65)
    cv.shape(ell(c0[0] + ax * Lb * 0.45 + nx_ * R_ * 1.05, c0[1] + ay * Lb * 0.45 + ny_ * R_ * 1.05, 0.03), '#c8ccd4', bevel=0.012, gloss=0.6, shadow=0, outline=0.65)
    return fin(cv, 'steel')


# ============================================================== wonders
def hz_taputapuatea():
    cv = Canvas(70321)
    rng = cv.rng
    dusk = not ICON
    hz = 0.47
    if dusk:
        cv.fill(vgrad('#1a1c48', '#f0905a', 0.0, hz))
        cv.add('#ffb070', rgrad(0.85, hz, 0.55, '#ffffff', '#000000')[..., 0] * 0.35)
        starfield(cv, 110, 1.3, big=5, mask=np.clip((0.30 - YN) / 0.12, 0, 1))
        seac = ('#3a6a8a', '#0e2a4a')
    else:
        cv.fill(vgrad('#3a8ad6', '#d0eef6', 0.0, hz))
        n = noise(rng, 5, 3)
        cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.45 * (YN < hz - 0.05) * (XN > 0.3))
        seac = ('#3ad0c8', '#1a8aa8')
    # Raiatea's far hills, the lagoon with its reef line
    K.hills(cv, hz - 0.035, '#4a6a7a' if dusk else '#5a8a7a', 0.03)
    cv.over(vgrad(seac[0], seac[1], hz, 0.60), band(hz, 0.62))
    cv.add('#ffffff', band(hz + 0.012, hz + 0.02, soft=2) * 0.45)
    cv.add('#ffd8a0' if dusk else '#ffffff', np.clip((np.sin(YN * 300 + noise(rng, 30, 2) * 6) - 0.82) * 3, 0, 1) * band(hz + 0.025, 0.60) * 0.35)
    if WIDE:
        cv.add('#ffb070', ell(1.03, 0.585, 0.16, 0.010, soft=3) * 0.45)
        voyaging_canoe(cv, 1.03, 0.578, 0.34, d=-1, sail=True, hull='#3a2414', sailc='#e0c088', dim=0.05, rim='#ffc080')
    # grass clearing
    gy = 0.585
    cv.over(np.clip(vgrad('#5a9a3a', '#2e6a24', gy, 1.0) * (0.9 + 0.2 * noise(rng, 20, 3))[..., None], 0, 1), band(gy, 1.02))
    if dusk:
        cv.mul(band(gy, 1.02), 0.35)
    # palms behind the marae
    if ICON:
        palms = ((0.40, 0.60, 0.36, 0.05), (0.62, 0.60, 0.44, -0.08), (0.80, 0.61, 0.40, 0.10), (0.94, 0.62, 0.30, -0.05))
    else:
        palms = ((-0.20, 0.62, 0.50, 0.12), (-0.06, 0.60, 0.40, -0.05), (0.10, 0.60, 0.30, 0.10), (0.50, 0.60, 0.26, -0.04), (0.68, 0.60, 0.36, 0.08))
    for (x, b, s, l) in palms:
        palm(cv, x, b, s, lean=l, leaf='#2e6a30' if not dusk else '#1e3a2a', trunk='#7a5a3a' if not dusk else '#4a3424')
    # the ahu of upright basalt slabs
    ax0, ax1 = (0.10, 0.92) if ICON else (-0.12, 0.84)
    ahu(cv, ax0, ax1, 0.53, 0.70, rng, col='#7e8084' if not dusk else '#6a6a70', sizes=(0.05, 0.09) if ICON else (0.035, 0.06))
    if dusk:
        cv.add('#ff9a50', rect(ax0, 0.53, ax1, 0.70, soft=2) * np.clip((XN - 0.2) / 1.0, 0, 1) * 0.18)
    # pale paved court
    court = poly([(XMIN - 0.1, 0.70), (XMAX + 0.1, 0.70), (XMAX + 0.1, 1.02), (XMIN - 0.1, 1.02)])
    court = court * np.clip((YN - 0.70) * 200, 0, 1)
    flagstones(cv, court, '#dcd6c4' if not dusk else '#b8a890', rng, 0.70, n=24 if ICON else 70, joint=mw(0.010, 0.0035), a=0.55)
    if dusk:
        cv.mul(court, 0.30)
        cv.add('#ffa060', court * 0.14)
        stones =[(-0.05, 0.86, 0.035, 0.16), (0.20, 0.80, 0.025, 0.10), (0.78, 0.82, 0.03, 0.12), (1.08, 0.88, 0.04, 0.18)]
        for (x, b, w, h) in stones:
            cv.shape(poly([(x - w, b), (x - w * 0.8, b - h), (x + w * 0.2, b - h * 1.06), (x + w, b - h * 0.9), (x + w, b)]), '#7a7672',
                     bevel=0.008, gloss=0.2, shadow=0.5, outline=0.6)
            cv.add('#ffa060', poly([(x + w * 0.2, b - h), (x + w, b - h * 0.9), (x + w, b)]) * 0.25)
    return fin(cv, 'gold', 'gold')


def hz_tabula_peutingeriana():
    cv = Canvas(70322)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#4a2c18', '#2a180c', 0.0, 1.0))
        wood = np.clip((np.sin((YN + XN * 0.25) * 60 + noise(rng, 6, 3) * 6) + 1) * 0.5, 0, 1)
        cv.img = np.clip(cv.img * (0.8 + 0.3 * wood[..., None]), 0, 1)
        cv.add('#ffc070', rgrad(0.6, 0.5, 0.6, '#ffffff', '#000000')[..., 0] * 0.15)
        peut_strip(cv, 0.10, 0.90, 0.455, 0.655, ang=16, rc=(0.5, 0.555), rome=0.60)
        return fin(cv, 'gold', 'gold')
    # splash: the scholar's table in lamplight
    cv.fill(vgrad('#1e120a', '#3a2414', 0.0, 0.45))
    cells, ends = [], []
    for i in range(9):
        for j in range(2):
            x0 = -0.22 + i * 0.17
            y0 = 0.04 + j * 0.17
            cells.append((x0 + 0.01, y0 + 0.01, x0 + 0.16, y0 + 0.16))
            for k in range(3):
                ends.append((x0 + 0.04 + k * 0.04 + (rng.random() - 0.5) * 0.01, y0 + 0.12 - (k % 2) * 0.04, 0.02, 0.02))
    cv.over('#0c0602', rects(cells) * 0.9)
    cv.shape(ells(ends), '#a89470', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.6, ow=0.004)
    tb = band(0.42, 1.02)
    wood = np.clip((np.sin((YN * 1.0 + XN * 0.08) * 90 + noise(rng, 5, 3) * 6) + 1) * 0.5, 0, 1)
    cv.over(np.clip(vgrad('#6a3e1e', '#3a200e', 0.42, 1.0) * (0.8 + 0.3 * wood[..., None]), 0, 1), tb)
    cv.shape(band(0.415, 0.43), '#7a4a26', bevel=0.004, shadow=0.3, outline=0.5)
    # lamplight
    lx, ly = 0.28, 0.43
    cv.add('#ffb050', rgrad(lx, ly, 1.1, '#ffffff', '#000000', 1.4)[..., 0] * 0.45)
    # milestone model, inkwell and quill
    ms = union(rect(-0.13, 0.30, -0.05, 0.50), ell(-0.09, 0.30, 0.04, 0.014))
    cv.shape(ms, '#d8d0bc', bevel=0.02, depth=1.4, gloss=0.35, shadow=0.5, outline=0.7)
    cv.shape(rect(-0.145, 0.49, -0.035, 0.52), '#b0a890', bevel=0.006, shadow=0.4, outline=0.6)
    cv.over('#8a8270', lines([((-0.12, 0.35), (-0.06, 0.35)), ((-0.12, 0.38), (-0.06, 0.38))], 0.004) * 0.7)
    cv.shape(ell(0.86, 0.47, 0.035, 0.022), '#1a1a22', bevel=0.012, gloss=0.6, shadow=0.45, outline=0.6)
    cv.shape(blade([(0.865, 0.46), (0.95, 0.30)], 0.004, 0.002), '#e8e0d0', bevel=0, shadow=0.2, outline=0.4)
    cv.shape(blade(bez((0.93, 0.36), (0.97, 0.31), (0.94, 0.27), 8), 0.03, 0.004), '#f0ece0', bevel=0.006, shadow=0.2, outline=0.5)
    oil_lamp(cv, lx, ly + 0.015, 0.10, col='#b8643a')
    # the long strip unrolled across the table
    peut_strip(cv, -0.20, 1.20, 0.55, 0.73, ang=-1.5, rc=(0.5, 0.64), rome=0.55, rollers=True)
    # open itinerary book
    bx, by = 1.02, 0.86
    pg = [poly([(bx - 0.20, by - 0.07), (bx, by - 0.05), (bx, by + 0.10), (bx - 0.21, by + 0.08)]),
          poly([(bx, by - 0.05), (bx + 0.20, by - 0.08), (bx + 0.22, by + 0.07), (bx, by + 0.10)])]
    cv.shape(poly([(bx - 0.22, by - 0.06), (bx + 0.22, by - 0.07), (bx + 0.24, by + 0.09), (bx, by + 0.12), (bx - 0.23, by + 0.10)]), '#6a2a1a',
             bevel=0.01, gloss=0.3, shadow=0.5, outline=0.6)
    for p in pg:
        cv.shape(p, '#f2e6c8', bevel=0.012, gloss=0.15, shadow=0, outline=0.5)
    strokes = []
    for k in range(7):
        y = by - 0.03 + k * 0.018
        strokes += [((bx - 0.18, y + 0.0), (bx - 0.03, y + 0.004)), ((bx + 0.03, y - 0.002), (bx + 0.18, y - 0.008))]
    cv.over('#5a4030', lines(strokes, 0.003) * 0.55)
    cv.over('#b02a20', lines([((bx - 0.17, by - 0.035), (bx - 0.09, by - 0.033))], 0.004) * 0.7)
    # a second lamp glow on the strip
    cv.add('#ffc070', ell(0.30, 0.62, 0.5, 0.14, soft=40) * 0.15)
    return fin(cv, 'gold', 'gold')


def hz_casa_de_contratacion():
    cv = Canvas(70323)
    rng = cv.rng
    if ICON:
        K.sky(cv, 'noon', horizon=0.70, clouds=0.25)
        # building
        bx0, bx1 = 0.12, 0.92
        cv.shape(rect(bx0, 0.31, bx1, 0.66), vgrad('#f0cc8a', '#cc9a5a', 0.3, 0.66), bevel=0.012, gloss=0.15, shadow=0.45, outline=0.65)
        texture(cv, rect(bx0, 0.31, bx1, 0.66), 20, 0.12)
        roof = poly([(bx0 - 0.03, 0.315), (bx1 + 0.03, 0.315), (bx1 - 0.03, 0.255), (bx0 + 0.03, 0.255)])
        cv.shape(roof, '#b8502e', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.65)
        cv.mul(roof * np.clip((np.sin(XN * 170) - 0.5) * 3, 0, 1), 0.3)
        # upper windows and balcony
        cv.shape(rects([(x - 0.025, 0.35, x + 0.025, 0.44) for x in (0.22, 0.34, 0.70, 0.82)]), '#3a2418', bevel=0.004, depth=-1, shadow=0, outline=0.5)
        cv.shape(rect(0.38, 0.445, 0.66, 0.465), '#4a3a30', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.6)
        # the chart hanging from the balcony
        chm = rect(0.42, 0.355, 0.62, 0.53)
        cv.shape(chm, '#f2e6c4', bevel=0.006, gloss=0.1, shadow=0.45, outline=0.6)
        cv.over('#6aa0c8', rect(0.44, 0.37, 0.60, 0.515) * 0.6)
        cv.over('#b88a4a', union(ell(0.585, 0.42, 0.025, 0.05), ell(0.46, 0.46, 0.022, 0.04)) * 0.9)
        cv.over('#3a3028', lines([((0.44, 0.38), (0.60, 0.51)), ((0.44, 0.51), (0.60, 0.38)), ((0.52, 0.37), (0.52, 0.515))], 0.006) * 0.5)
        # arcade
        ar = Z()
        for x in np.linspace(0.20, 0.84, 5):
            ar = union(ar, rect(x - 0.05, 0.56, x + 0.05, 0.66), ell(x, 0.56, 0.05, 0.05))
        cv.over(vgrad('#3a2416', '#5a3a26', 0.5, 0.66), ar)
        cv.shape(sub(rect(bx0, 0.49, bx1, 0.66), ar) * band(0.49, 0.665), vgrad('#f0cc8a', '#d8a868', 0.49, 0.66), bevel=0.008, gloss=0.2, shadow=0, outline=0.5)
        # banner on a pole at the right
        cv.shape(rect(0.875, 0.10, 0.885, 0.26), '#3a2a20', bevel=0, shadow=0.2, outline=0.5)
        bn = poly([(0.885, 0.11), (0.97, 0.12), (0.96, 0.24), (0.885, 0.23)])
        cv.shape(bn, '#b82024', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.6)
        cv.over('#f0c040', sub(bn, poly([(0.893, 0.123), (0.958, 0.13), (0.95, 0.225), (0.893, 0.218)])) * 0.95)
        # quay and river
        cv.shape(band(0.66, 0.72), '#b8a688', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.6)
        bricks(cv, band(0.66, 0.72), row=0.02, a=0.25)
        cv.over(vgrad('#4a8ab0', '#1e4a6a', 0.72, 1.0), band(0.72, 1.02))
        cv.add('#ffffff', np.clip((np.sin(YN * 260 + noise(rng, 30, 2) * 6) - 0.8) * 3, 0, 1) * band(0.73, 1.0) * 0.25)
        galleon(cv, 0.64, 0.90, 0.48, d=-1, sailc='#f2e8cc')
        return fin(cv, 'gold', 'gold')
    # splash: the pilots' examination in the Alcazar, about 1520
    cv.fill(vgrad('#e8cf9e', '#c8a672', 0.0, 0.72))
    texture(cv, band(0, 0.72), 10, 0.12)
    # arcade gallery along the top
    top_ar = Z()
    for x in np.arange(-0.30, 1.35, 0.20):
        top_ar = union(top_ar, ell(x, 0.03, 0.085, 0.06))
    cv.over('#7a5a3a', top_ar * 0.7)
    # arch at the right with the river and galleons
    ax0, ax1 = 0.86, 1.18
    am = union(rect(ax0, 0.22, ax1, 0.73), ell((ax0 + ax1) / 2, 0.22, (ax1 - ax0) / 2, 0.14))
    cv.over(vgrad('#8ac0e8', '#e8f2f6', 0.08, 0.50), am)
    cv.over(vgrad('#4a8aa8', '#2a5a78', 0.50, 0.73), am * band(0.50, 0.75))
    galleon(cv, 1.04, 0.58, 0.40, d=-1, sailc='#f2e8cc')
    galleon(cv, 0.94, 0.54, 0.26, d=1, sailc='#e8dcc0', dim=0.15)
    cv.shape(sub(union(rect(ax0 - 0.03, 0.08, ax1 + 0.03, 0.75), Z()), am) * (XN > ax0 - 0.031) * (XN < ax1 + 0.031) * (YN < 0.75),
             '#d8b882', bevel=0.012, gloss=0.2, shadow=0, outline=0.6)
    # the master chart on the wall
    cx0, cy0, cx1, cy1 = -0.04, 0.08, 0.76, 0.50
    chm = rect(cx0, cy0, cx1, cy1)
    cv.shape(chm, vgrad('#f4e8c8', '#e2d0a2', cy0, cy1), bevel=0.008, gloss=0.1, shadow=0.5, outline=0.65)
    n1 = noise(rng, 8, 3)
    sea = chm * 1.0
    cv.over('#a8c8d0', sea * 0.35)
    nw = np.clip(((0.10 - XN) / 0.05 + (n1 - 0.5) * 2.5) * 2, 0, 1) * np.clip((YN - 0.10) / 0.02, 0, 1) * chm
    sa = np.clip(((0.16 - np.abs(XN - 0.10) - np.abs(YN - 0.40) * 0.6) / 0.03 + (n1 - 0.5) * 2) * 2, 0, 1) * chm
    eu = np.clip(((XN - 0.58) / 0.04 + (n1 - 0.5) * 2.5 - np.abs(YN - 0.25) * 2) * 2, 0, 1) * chm
    lands = np.clip(nw + sa + eu, 0, 1)
    cv.over('#d8b07a', lands * 0.95)
    cv.over('#6a4a2a', np.clip(np.clip(blur(lands, 0.003) * 2.2, 0, 1) - lands, 0, 1) * 0.8)
    for (rx, ry) in ((0.36, 0.28), (0.14, 0.18), (0.62, 0.42)):
        rl = lines([((rx, ry), (rx + 0.6 * math.cos(a), ry + 0.6 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 0.0018)
        cv.over('#5a4a3a', rl * chm * 0.35)
    compass_rose(cv, 0.36, 0.28, 0.055)
    cv.over('#c02a20', lines([((0.62, 0.42), (0.12, 0.30))], 0.003) * 0.5)
    cv.shape(ells([(x, y, 0.008, 0.008) for x in (cx0 + 0.01, cx1 - 0.01) for y in (cy0 + 0.01, cy1 - 0.01)]), '#6a6a6a', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5)
    # floor tiles
    tile_floor(cv, 0.725, 0.45, 0.36, '#b8704a', joint='#5a2a18', a=0.5, rows=8)
    # examiners behind the long table
    for (x, body, hat, d) in ((0.10, '#1e1a22', '#141016', 1), (0.30, '#3a1a20', '#1a1014', 1), (0.50, '#1e1e26', '#141016', -1)):
        m, hand, (hx, hy), hr = human(cv, x, 0.86, 0.40, d=d, body=body, skin='#d8a888', hair='#3a2a1e', arm=(60, 90), arm2=(40, 80))
        cv.shape(union(ell(hx, hy - hr * 0.6, hr * 1.25, hr * 0.55), rect(hx - hr * 0.9, hy - hr * 1.2, hx + hr * 0.9, hy - hr * 0.5)), hat,
                 bevel=0.004, gloss=0.3, shadow=0, outline=0.5)
        cv.shape(ell(hx, hy + hr * 1.25, hr * 1.2, hr * 0.35), '#f4f0e6', bevel=0.004, shadow=0, outline=0.4)
    tbl = rect(-0.12, 0.60, 0.78, 0.66)
    cv.shape(tbl, '#2a5a3a', bevel=0.01, gloss=0.2, shadow=0.4, outline=0.6)
    cv.shape(rect(-0.12, 0.66, 0.78, 0.80), vgrad('#2e6a42', '#1a4028', 0.66, 0.80), bevel=0.01, gloss=0.15, shadow=0.4, outline=0.6)
    cv.over('#d8b048', band(0.785, 0.80) * (XN > -0.12) * (XN < 0.78) * 0.9)
    globe(cv, 0.66, 0.535, 0.055, '#3a6aa8', land='#c8a860', cloud=None, atmo=None, light=(-0.5, -0.7), scale=20)
    cv.shape(union(arc(0.66, 0.535, 0.066, 0.066, 200, 520, 0.006), rect(0.655, 0.59, 0.665, 0.61)), '#c89a48', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5)
    dividers(cv, (0.42, 0.585), (0.36, 0.635), (0.47, 0.64), 0.012)
    cv.shape(poly([(0.12, 0.61), (0.26, 0.605), (0.27, 0.64), (0.13, 0.645)]), '#f2e8d0', bevel=0.004, shadow=0.3, outline=0.5)
    # pilots in dark cloaks standing before them
    for (x, s, cl, d, hair) in ((-0.10, 0.62, '#22222a', 1, '#2a1e16'), (0.10, 0.58, '#2a2028', 1, '#4a3424'), (0.66, 0.56, '#1e2430', -1, '#1e1610')):
        b = 1.02
        m, hand, (hx, hy), hr = human(cv, x, b, s, d=d, body=cl, skin='#c89a74', hair=hair, arm=(10, 20), arm2=0, back=(d == 1),
                                      legs='#2a2420')
        cape = union(poly([(x - s * 0.13, b - s * 0.77), (x + s * 0.13, b - s * 0.77), (x + s * 0.20, b - s * 0.42), (x + s * 0.27, b - s * 0.20),
                           (x + s * 0.05, b - s * 0.17), (x - s * 0.08, b - s * 0.21), (x - s * 0.27, b - s * 0.18), (x - s * 0.20, b - s * 0.42)]),
                     ell(x, b - s * 0.75, s * 0.15, s * 0.05))
        cv.shape(cape, cl, bevel=s * 0.05, gloss=0.25, shadow=0.3, outline=0.6)
        cv.mul(cape * np.clip(np.sin((XN - x) / s * 40) - 0.3, 0, 1), 0.3)
        cv.shape(ell(hx, hy + hr * 1.05, hr * 1.15, hr * 0.32), '#f2ece0', bevel=0.004, shadow=0, outline=0.4)
        cv.shape(union(ell(hx, hy - hr * 0.5, hr * 1.5, hr * 0.4), ell(hx, hy - hr * 0.8, hr * 0.9, hr * 0.6)), '#18141a', bevel=0.004, gloss=0.3, shadow=0, outline=0.5)
    cv.add('#fff0c8', poly([(0.86, 0.73), (1.18, 0.73), (1.30, 1.02), (0.70, 1.02)], soft=12) * 0.15)
    return fin(cv, 'gold', 'gold')


def hz_struve_geodetic_arc():
    cv = Canvas(70324)
    rng = cv.rng
    if ICON:
        K.sky(cv, 'arctic', horizon=0.56, clouds=0.25)
        hz = 0.56
        cv.over(vgrad('#3a6a8a', '#1a3a56', hz, 0.80), band(hz, 0.82))
        cv.add('#ffffff', np.clip((np.sin(YN * 240 + noise(rng, 30, 2) * 6) - 0.8) * 3, 0, 1) * band(hz + 0.01, 0.8) * 0.3)
        land = poly([(0.30, hz + 0.02), (0.42, hz - 0.03), (0.60, hz - 0.05), (0.80, hz - 0.07), (1.0, hz - 0.06), (1.0, hz + 0.08), (0.30, hz + 0.05)])
        cv.shape(land, vgrad('#7a8a7a', '#4a5a50', hz - 0.07, hz + 0.08), bevel=0.01, gloss=0.1, shadow=0.2, outline=0.5)
        # the chain of triangles running off across the land
        pts = [(0.62, 0.63), (0.70, 0.52), (0.78, 0.58), (0.85, 0.50), (0.91, 0.555)]
        segs = [(pts[i], pts[j]) for (i, j) in ((0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (2, 4), (3, 4))]
        dots = []
        for (p, q) in segs:
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            for t in np.arange(0, 1, 0.026 / L):
                dots.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, 0.0085, 0.0085))
        cv.add('#fff4b8', ells(dots) * 1.0)
        cv.shape(ells([(x, y, 0.011, 0.011) for (x, y) in pts[1:]]), '#ffe080', bevel=0.004, gloss=0.4, shadow=0, outline=0.5, ow=0.006)
        # bare rock foreground
        rock = poly([(XMIN - 0.1, 1.02), (XMIN - 0.1, 0.80), (0.10, 0.76), (0.30, 0.74), (0.52, 0.78), (0.72, 0.75), (0.95, 0.80), (XMAX + 0.1, 0.78), (XMAX + 0.1, 1.02)])
        cv.shape(rock, vgrad('#9a9a98', '#5a5a5c', 0.74, 1.0), bevel=0.03, gloss=0.2, shadow=0.3, outline=0.6)
        texture(cv, rock, 16, 0.3)
        cv.over('#4a4a4c', lines([((0.12, 0.84), (0.30, 0.90)), ((0.70, 0.86), (0.90, 0.95))], 0.008) * 0.5)
        obelisk_globe(cv, 0.42, 0.87, 0.70, 0.105, col='#a4a6a6', globec='#c08640')
        return fin(cv, 'gold', 'gold')
    # splash: measuring the arc, 1820s
    cv.fill(vgrad('#5f8fc4', '#e2eef6', 0.0, 0.56))
    n = noise(rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.58) * 2.4, 0, 1) * 0.35 * (YN < 0.3))
    # line of hills with signal towers fading to the horizon
    ridges = [(0.52, '#a8bcc8', 0.015), (0.55, '#94aab8', 0.02), (0.585, '#7a9488', 0.025)]
    tops = []
    for k, (y, col, amp) in enumerate(ridges):
        K.hills(cv, y, col, amp)
    cv.over(vgrad('#6a8ab0', '#4a6a8a', 0.60, 0.70), poly([(0.40, 0.62), (1.30, 0.61), (1.30, 0.68), (0.40, 0.70)], soft=2))
    cv.over(vgrad('#7a9468', '#4a6a3a', 0.62, 1.0), poly([(0.35, 1.02), (0.40, 0.68), (0.80, 0.66), (1.30, 0.65), (1.30, 1.02)]))
    far = [(1.12, 0.505, 0.07), (0.90, 0.52, 0.055), (0.70, 0.535, 0.04), (0.56, 0.55, 0.03)]
    for (x, b, h) in far:
        cv.shape(lattice(x, b, h, wb=0.5, wt=0.3, n=3, lw=0.0025), '#5a5048', bevel=0, shadow=0, outline=0.2, ow=0.002)
        cv.shape(poly([(x - h * 0.25, b - h), (x, b - h * 1.25), (x + h * 0.25, b - h)]), '#e8e4dc', bevel=0, shadow=0, outline=0.3, ow=0.002)
    # the next hill with its signal mast
    K.hills(cv, 0.60, '#6a8a5a', 0.01)
    mx, mb = 1.08, 0.60
    cv.shape(line([(mx, mb), (mx, mb - 0.18)], 0.006), '#4a3a2a', bevel=0, shadow=0, outline=0.3, ow=0.002)
    cv.shape(poly([(mx, mb - 0.18), (mx + 0.045, mb - 0.165), (mx, mb - 0.15)]), '#d83a2a', bevel=0, shadow=0, outline=0.3, ow=0.002)
    # sight lines
    tx, ty = 0.20, 0.235
    sl = Z()
    for (x, b, h) in far + [(mx, mb, 0.18)]:
        p, q = (tx + 0.02, ty), (x, b - h * 1.1)
        sl = union(sl, line([p, q], 0.0018))
    cv.add('#fff6c8', sl * 0.35)
    # the big hill with the observing tower
    hill = poly([(XMIN - 0.1, 1.02), (XMIN - 0.1, 0.62), (-0.05, 0.52), (0.10, 0.47), (0.25, 0.46), (0.42, 0.52), (0.58, 0.66), (0.68, 0.80), (0.75, 1.02)])
    cv.shape(hill, vgrad('#6a7a4a', '#3a4a2a', 0.46, 1.0), bevel=0.03, gloss=0.1, shadow=0.35, outline=0.6)
    texture(cv, hill, 22, 0.3)
    for k, (x, y, r) in enumerate(((0.04, 0.60, 0.035), (0.36, 0.64, 0.04), (-0.16, 0.82, 0.06), (0.50, 0.80, 0.045), (0.12, 0.92, 0.07))):
        lump(cv, x, y, r, col='#8a8a84', light=(-0.7, -0.5), seed=70 + k, rim=0.3)
        cv.mul(blur(ell(x + r * 0.3, y + r * 0.7, r * 1.1, r * 0.3), 0.01), 0.4)
    # wooden signal tower: outer scaffold and the central pier
    tm = lattice(tx, 0.48, 0.25, wb=0.80, wt=0.62, n=4, lw=0.008)
    cv.shape(tm, '#7a5a3a', bevel=0.002, gloss=0.2, shadow=0.3, outline=0.5, ow=0.003)
    cv.shape(rect(tx - 0.14, ty, tx + 0.14, ty + 0.02), '#8a6a44', bevel=0.005, gloss=0.2, shadow=0.3, outline=0.55, ow=0.003)
    cv.shape(rects([(tx - 0.13, ty - 0.14, tx - 0.12, ty), (tx + 0.12, ty - 0.14, tx + 0.13, ty)]), '#6a4a2a', bevel=0, shadow=0.2, outline=0.4, ow=0.002)
    tent = poly([(tx - 0.17, ty - 0.13), (tx, ty - 0.21), (tx + 0.17, ty - 0.13), (tx + 0.16, ty - 0.11), (tx - 0.16, ty - 0.11)])
    cv.shape(tent, '#f4eee2', bevel=0.012, gloss=0.2, shadow=0.35, outline=0.6, ow=0.003)
    cv.over('#c8bca8', lines([((tx, ty - 0.21), (tx - 0.08, ty - 0.115)), ((tx, ty - 0.21), (tx + 0.08, ty - 0.115))], 0.003) * 0.6)
    cv.mul(rect(tx - 0.12, ty - 0.11, tx + 0.12, ty, soft=6), 0.2)
    cv.shape(rect(tx - 0.014, ty - 0.035, tx + 0.014, ty), '#9a8a70', bevel=0.004, gloss=0.2, shadow=0, outline=0.5, ow=0.003)
    theodolite(cv, tx, ty - 0.04, 0.30, brass='#e8b850', tele_ang=-4)
    for (x, d, c, arm) in ((tx - 0.085, 1, '#2a3a5a', (80, 95)), (tx + 0.09, -1, '#3a2a22', (40, 60))):
        human(cv, x, ty + 0.002, 0.115, d=d, body=c, skin='#d8a888', hair='#3a2a1e', arm=arm, sh=0.1)
    # station obelisk at the foot of the hill
    obelisk_globe(cv, 0.86, 0.92, 0.40, 0.055, col='#a4a6a6', globec='#c08640')
    if WIDE:
        K.tree(cv, 1.18, 0.95, 0.30, 'pine', leaf='#2a4a32')
        K.tree(cv, 1.05, 0.97, 0.22, 'pine', leaf='#2e5236')
    return fin(cv, 'gold', 'gold')


def hz_royal_geographical_society():
    cv = Canvas(70325)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#7a9ac0', '#dce4ea', 0.0, 0.86))
        n = noise(rng, 5, 3)
        cv.over('#f4f4f4', np.clip((n - 0.5) * 2.4, 0, 1) * 0.35)
        brick = '#b04a32'
        # chimneys (behind the gables)
        cv.shape(rects([(0.46, 0.13, 0.52, 0.34), (0.80, 0.16, 0.86, 0.36)]), brick, bevel=0.01, gloss=0.2, shadow=0.35, outline=0.65)
        cv.shape(rects([(0.455, 0.12, 0.525, 0.145), (0.795, 0.15, 0.865, 0.175)]), '#e8e2d6', bevel=0.004, shadow=0, outline=0.55)
        # roof and the two Dutch gables
        cv.shape(poly([(0.14, 0.42), (0.88, 0.42), (0.86, 0.30), (0.18, 0.30)]), '#5a4a48', bevel=0.012, gloss=0.2, shadow=0.35, outline=0.6)
        g1 = poly([(0.52, 0.42), (0.52, 0.30), (0.56, 0.30), (0.56, 0.25), (0.60, 0.25), (0.63, 0.20), (0.69, 0.18), (0.75, 0.20), (0.78, 0.25),
                   (0.82, 0.25), (0.82, 0.30), (0.86, 0.30), (0.86, 0.42)])
        g2 = poly([(0.18, 0.42), (0.18, 0.33), (0.21, 0.33), (0.23, 0.29), (0.28, 0.27), (0.33, 0.29), (0.35, 0.33), (0.38, 0.33), (0.38, 0.42)])
        front = union(rect(0.14, 0.40, 0.88, 0.87), g1, g2)
        cv.shape(front, vgrad('#c4583a', '#8a3a24', 0.18, 0.87), bevel=0.012, gloss=0.15, shadow=0.45, outline=0.65)
        bricks(cv, front, row=0.018, a=0.18)
        cv.over('#ece6da', union(rect(0.14, 0.395, 0.88, 0.41), rect(0.14, 0.62, 0.88, 0.632)) * 0.9)
        cv.over('#ece6da', union(*[sub(dilate, g) for dilate, g in ((shift(g1, 0, -0.008), g1), (shift(g2, 0, -0.008), g2))]) * 0.9)
        # white-framed windows
        wins = [(x, 0.46, x + 0.07, 0.58) for x in (0.20, 0.56, 0.72)] + [(x, 0.67, x + 0.07, 0.79) for x in (0.56, 0.72)] + [(0.64, 0.23, 0.70, 0.29), (0.25, 0.345, 0.31, 0.39)]
        cv.shape(rects([(a - 0.008, b - 0.008, c + 0.008, d + 0.008) for (a, b, c, d) in wins]), '#f2eee6', bevel=0.004, gloss=0.2, shadow=0.25, outline=0.6)
        cv.shape(rects(wins), '#2a3444', bevel=0.004, depth=-1, gloss=0.4, shadow=0, outline=0.3)
        cv.over('#f2eee6', rects([(a, (b + d) / 2 - 0.004, c, (b + d) / 2 + 0.004) for (a, b, c, d) in wins]) * 0.9)
        # door with a stone surround
        cv.shape(union(rect(0.36, 0.66, 0.50, 0.87), ell(0.43, 0.66, 0.07, 0.05)), '#ece6da', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.6)
        cv.shape(union(rect(0.38, 0.68, 0.48, 0.87), ell(0.43, 0.68, 0.05, 0.035)), '#3a2418', bevel=0.006, depth=-1, shadow=0, outline=0.4)
        # statue of an explorer in a niche
        nm = union(rect(0.25, 0.45, 0.31, 0.58), ell(0.28, 0.45, 0.03, 0.03))
        cv.shape(nm, '#ece6da', bevel=0.006, gloss=0.2, shadow=0, outline=0.6)
        cv.shape(union(rect(0.255, 0.46, 0.305, 0.575), ell(0.28, 0.46, 0.025, 0.025)), '#5a4a40', bevel=0.004, depth=-1, shadow=0, outline=0.3)
        cv.shape(union(K.figure(0.28, 0.575, 0.12), ell(0.28, 0.465, 0.012)), '#3a3a2e', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5)
        # pavement and the big globe on its stand before the door
        cv.over(vgrad('#a8a49c', '#7a7670', 0.87, 1.0), band(0.87, 1.02))
        gx, gy, gr = 0.24, 0.735, 0.105
        cv.shape(poly([(gx - 0.05, 0.90), (gx + 0.05, 0.90), (gx + 0.02, 0.83), (gx - 0.02, 0.83)]), '#4a4038', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.6)
        globe(cv, gx, gy, gr, '#2a5aa8', land='#e8c060', cloud=None, atmo=None, light=(-0.6, -0.6), scale=6, thr=0.52, night=0.25)
        cv.shape(arc(gx, gy, gr + 0.015, gr + 0.015, 120, 420, 0.016), '#e0b040', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.6)
        cv.over('#f0d070', arc(gx, gy, gr, gr * 0.28, 0, 180, 0.008) * 0.8)
        return fin(cv, 'silver', 'silver')
    # splash: an evening lecture, about 1860
    cv.fill(vgrad('#2a1a10', '#4a2e1a', 0.0, 0.75))
    pan = (np.abs(np.sin(XN * math.pi / 0.20)) < 0.05).astype(np.float32)
    cv.mul(blur(pan, 0.002), 0.4)
    for (x, y) in ((-0.13, 0.22), (1.13, 0.22)):
        gas_lamp(cv, x, y, 0.05)
    cv.add('#ffc070', rgrad(0.5, 0.25, 0.9, '#ffffff', '#000000', 1.5)[..., 0] * 0.25)
    # the great hand-drawn map of the African lakes
    mx0, my0, mx1, my1 = 0.14, 0.05, 0.92, 0.58
    mp = rect(mx0, my0, mx1, my1)
    cv.shape(mp, vgrad('#f6ecd2', '#e4d4ac', my0, my1), bevel=0.008, gloss=0.1, shadow=0.55, outline=0.65)
    texture(cv, mp, 12, 0.1)
    lakec = '#5a8ac0'
    lakes = union(rot(ell(0.42, 0.36, 0.018, 0.12), -18, 0.42, 0.36), ell(0.60, 0.21, 0.068, 0.058), rot(ell(0.62, 0.48, 0.014, 0.085), 8, 0.62, 0.48),
                  rot(ell(0.47, 0.13, 0.011, 0.038), -30, 0.47, 0.13), ell(0.465, 0.22, 0.016, 0.014), ell(0.51, 0.40, 0.014, 0.01))
    ln = noise(rng, 40, 2)
    lakes = np.clip((blur(lakes, 0.006) - 0.5 + (ln - 0.5) * 0.6) * 6, 0, 1)
    cv.over(lakec, lakes * 0.9)
    cv.over('#2a3a5a', np.clip(np.clip(blur(lakes, 0.002) * 2.2, 0, 1) - lakes, 0, 1) * 0.8)
    riv = lines([bez((0.60, 0.13), (0.58, 0.09), (0.56, 0.05), 8), bez((0.40, 0.42), (0.28, 0.40), (0.24, 0.30), 10),
                 bez((0.24, 0.30), (0.20, 0.20), (0.15, 0.24), 8), bez((0.63, 0.57), (0.70, 0.54), (0.78, 0.57), 8)], 0.003)
    cv.over(lakec, riv * 0.8)
    hatch = []
    for (x, y) in ((0.30, 0.20), (0.33, 0.24), (0.74, 0.30), (0.77, 0.34), (0.52, 0.30), (0.80, 0.14), (0.83, 0.18)):
        hatch += [((x - 0.012, y + 0.01), (x, y - 0.01)), ((x, y - 0.01), (x + 0.012, y + 0.01))]
    cv.over('#6a5038', lines(hatch, 0.0025) * 0.7)
    cv.over('#c03a2a', lines([[(0.26, 0.46), (0.36, 0.40), (0.44, 0.30), (0.52, 0.26), (0.58, 0.22)]], 0.0025) * 0.6)
    # table with globes and instruments
    tx0, tx1 = 0.86, 1.30
    cv.shape(rect(tx0, 0.62, tx1, 0.66), '#5a3418', bevel=0.006, gloss=0.3, shadow=0.45, outline=0.6)
    cv.shape(rects([(tx0 + 0.03, 0.66, tx0 + 0.05, 0.80), (tx1 - 0.05, 0.66, tx1 - 0.03, 0.80)]), '#3a2010', bevel=0.004, shadow=0.3, outline=0.6)
    globe(cv, 0.98, 0.535, 0.065, '#3a6aa8', land='#d8b868', cloud=None, atmo=None, light=(-0.6, -0.6), scale=14, night=0.2)
    cv.shape(union(arc(0.98, 0.535, 0.075, 0.075, 200, 520, 0.006), rect(0.975, 0.60, 0.985, 0.62)), '#c89a48', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5)
    cv.add('#ffd080', ell(0.95, 0.51, 0.02, 0.014, soft=4) * 0.4)
    theodolite(cv, 1.14, 0.585, 0.17, brass='#d8aa48')
    cv.shape(blade([(1.04, 0.615), (1.10, 0.59)], 0.012, 0.009), '#3a2a20', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5)
    # the explorer at the map with his pointer
    ex, eb = 0.06, 0.80
    m, hand, (hx, hy), hr = human(cv, ex, eb, 0.46, d=1, body='#2a2422', skin='#d8a080', hair='#4a3020', arm=(130, 115), arm2=(20, 40), legs='#22201e')
    beard = union(ell(hx + hr * 0.30, hy + hr * 0.72, hr * 0.62, hr * 0.62), ell(hx - hr * 0.35, hy + hr * 0.25, hr * 0.32, hr * 0.5))
    cv.shape(beard, '#5a3a22', bevel=0.004, gloss=0.2, shadow=0, outline=0.5)
    cv.over('#2a1a10', ell(hx + hr * 0.45, hy - hr * 0.12, hr * 0.12, hr * 0.12) * 0.9)
    if hand is not None:
        cv.shape(line([hand, (0.42, 0.32)], 0.006), '#3a2614', bevel=0, shadow=0.2, outline=0.4, ow=0.003)
    # the members on their benches
    for (y, s, coat, dim) in ((0.72, 0.075, '#24201e', 0.15), (0.81, 0.10, '#1e1c1c', 0.08), (0.93, 0.13, '#181616', 0.0)):
        cv.shape(band(y + s * 0.15, y + s * 0.42), '#5a3418', bevel=0.004, gloss=0.3, shadow=0.4, outline=0.6)
        bench_row(cv, y, s, coat, rng, dim=dim)
    cv.add('#ffc070', rgrad(0.5, 0.0, 1.0, '#ffffff', '#000000', 2.0)[..., 0] * 0.08)
    return fin(cv, 'silver', 'silver')


ICONS = {
    'hz_tech_wayfinding': hz_tech_wayfinding,
    'hz_tech_geography': hz_tech_geography,
    'hz_tech_pilgrimage': hz_tech_pilgrimage,
    'hz_tech_map_projection': hz_tech_map_projection,
    'hz_tech_geodesy': hz_tech_geodesy,
    'hz_tech_satellite_navigation': hz_tech_satellite_navigation,
    'hz_tech_pulsar_navigation': hz_tech_pulsar_navigation,
    'hz_wayfinders_lodge': hz_wayfinders_lodge,
    'hz_taputapuatea': hz_taputapuatea,
    'hz_geographers_school': hz_geographers_school,
    'hz_mansio': hz_mansio,
    'hz_tabula_peutingeriana': hz_tabula_peutingeriana,
    'hz_pilgrim_hospice': hz_pilgrim_hospice,
    'hz_pilgrim_badge_workshop': hz_pilgrim_badge_workshop,
    'hz_chart_house': hz_chart_house,
    'hz_casa_de_contratacion': hz_casa_de_contratacion,
    'hz_trigonometrical_survey_office': hz_trigonometrical_survey_office,
    'hz_struve_geodetic_arc': hz_struve_geodetic_arc,
    'hz_royal_geographical_society': hz_royal_geographical_society,
    'hz_satellite_reference_station': hz_satellite_reference_station,
    'hz_pulsar_timing_station': hz_pulsar_timing_station,
}

WONDERS = ['hz_taputapuatea', 'hz_tabula_peutingeriana', 'hz_casa_de_contratacion', 'hz_struve_geodetic_arc', 'hz_royal_geographical_society']

if __name__ == '__main__':
    from sheet import run
    keys = None
    if MODE == 'splash' and len(sys.argv) <= 1:
        keys = WONDERS
    run('icons_r7_tc', 'r7_tc', keys=keys, procs=int(os.environ.get('TC_PROCS', '6')))
