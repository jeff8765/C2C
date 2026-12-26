"""Horizons round 3 "Orbitals", batch OW part B: ten wonders of the orbital age.

One scene function per wonder renders the 64 px button (icon mode) and the 720 x 480 splash.
World Wonders finish with fin(cv, 'gold', 'gold'); National Wonders (Bernal Academy, Space Studies
Institute) with fin(cv, 'silver', 'silver').
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_people as KP

ICONS = {}


def reg(fn):
    ICONS[fn.__name__] = fn
    return fn


# ============================================================== generic helpers
def polys(pl, soft=0.6):
    """One mask from many polygons."""
    im, d = _P._new()
    for pts in pl:
        d.polygon(_P._p(pts), fill=255)
    return _P._arr(im, soft)


def ells(es, soft=0.6):
    """One mask from many ellipses [(cx, cy, rx, ry), ...]."""
    im, d = _P._new()
    for (cx, cy, rx, ry) in es:
        d.ellipse([_P._px(cx - rx), (cy - ry) * U, _P._px(cx + rx), (cy + ry) * U], fill=255)
    return _P._arr(im, soft)


def segs(pl, w, soft=0.6):
    """One mask from many polylines of width w."""
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for pts in pl:
        d.line(_P._p(list(pts)), fill=255, width=ww, joint='curve')
    return _P._arr(im, soft)


def smooth(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def rad(cx, cy, r, p=1.5):
    return np.clip(1 - np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r, 0, 1) ** p


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow)


def glint(cv, x, y, r=0.02, col='#ffffff', a=0.9):
    m = union(line([(x - r, y), (x + r, y)], r * 0.12, soft=1.0), line([(x, y - r), (x, y + r)], r * 0.12, soft=1.0))
    cv.glow(ell(x, y, r * 0.3), col, r * 0.6, 0.8)
    cv.add(col, m * a)


def sun(cv, x, y, r, core='#fffbea', halo='#ffb040', size=0.12, k=1.0):
    cv.glow(ell(x, y, r), halo, size, 0.9 * k)
    cv.add(halo, blur(ell(x, y, r * 1.5), r * 0.7) * 0.6 * k)
    cv.over(rgrad(x, y, r, core, mix(core, halo, 0.45), 2.0), ell(x, y, r, soft=1.2))


def sph(col, cx, cy, r, light=(-0.6, -0.65), amb=0.10, spec=0.55, sp=24):
    """Hard-lit sphere colour (space light: black shadow side)."""
    dx = (XN - cx) / r
    dy = (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lx, ly = light
    lz = 0.5
    n = math.sqrt(lx * lx + ly * ly + lz * lz)
    lam = np.clip((dx * lx + dy * ly + dz * lz) / n, 0, 1)
    base = col if (isinstance(col, np.ndarray) and col.ndim == 3) else C(col)
    out = base * (amb + (1 - amb) * lam)[..., None] + spec * (lam ** sp)[..., None]
    return np.clip(out, 0, 1)


def ball(cv, x, y, r, col, light=(-0.6, -0.65), amb=0.12, ol=0.5, sh=0.0, spec=0.55):
    cv.shape(ell(x, y, r), sph(col, x, y, r, light, amb, spec), bevel=0, shadow=sh, outline=ol, grad=0, ow=0.006)


def rell(cx, cy, rx, ry, ang=0.0, n=48, a0=0.0, a1=360.0):
    """Points of an ellipse rotated by ang degrees (counter-clockwise on screen)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        u, v = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + u * ca + v * sa, cy - u * sa + v * ca))
    return pts


def lumpy(cx, cy, r, seed, k=0.16, n=36, sx=1.0):
    rg = np.random.default_rng(seed)
    ph = rg.random(4) * 6.283
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + k * (0.6 * math.sin(2 * a + ph[0]) + 0.4 * math.sin(3 * a + ph[1]) + 0.3 * math.sin(5 * a + ph[2])
                           + 0.15 * math.sin(9 * a + ph[3])))
        pts.append((cx + rr * sx * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts, soft=1.0)


def rock(cv, cx, cy, r, seed, col='#5a524a', light=(-0.6, -0.65), k=0.18, sx=1.0, craters=4, amb=0.08):
    """Hard-lit lumpy asteroid / comet nucleus; returns its mask."""
    m = lumpy(cx, cy, r, seed, k, sx=sx)
    rg = np.random.default_rng(seed + 7)
    base = full3(col) * (0.75 + 0.5 * noise(rg, 18 / max(r, 0.05) * 0.15 + 6, 3)[..., None])
    cv.shape(m, sph(np.clip(base, 0, 1), cx, cy, r * 1.1, light, amb, 0.12, 8), bevel=r * 0.15, depth=0.8, gloss=0.05,
             shadow=0, outline=0.5, grad=0)
    for _ in range(craters):
        a = rg.random() * 6.283
        d = rg.random() ** 0.7 * r * 0.65
        x, y = cx + d * math.cos(a) * sx, cy + d * math.sin(a)
        rr = r * (0.08 + 0.14 * rg.random())
        cm = ell(x, y, rr, rr * 0.8, soft=1.2) * m
        cv.mul(cm, 0.35)
        cv.add('#ffffff', sub(shift(cm, light[0] * -0.25 * rr, light[1] * -0.25 * rr), cm) * m * 0.12)
    return m


def space_bg(cv, top, bottom, n=60, neb=None, nk=0.35):
    cv.fill(vgrad(top, bottom))
    if neb:
        nn = noise(cv.rng, 3, 4)
        cv.add(neb, np.clip((nn - 0.45) * 2.0, 0, 1) * nk)
    K.stars(cv, n)


def mini_cyl(cv, x, y, L, D, ang, col='#d8dde6', win='#ffe2a0', light=(-0.6, -0.65)):
    """Small capsule habitat with a lit window strip."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    body = line([(x - L / 2 * ca, y + L / 2 * sa), (x + L / 2 * ca, y - L / 2 * sa)], D)
    cv.shape(body, col, bevel=D * 0.45, depth=1.4, gloss=0.5, shadow=0, outline=0.5, ow=0.005)
    cv.over(win, line([(x - L * 0.36 * ca, y + L * 0.36 * sa), (x + L * 0.36 * ca, y - L * 0.36 * sa)], D * 0.22) * 0.9)


def mini_wheel(cv, x, y, R, tilt=0.0, k=0.4, col='#e4e8ee', win='#ffd890'):
    tube = max(0.006, R * 0.2)
    rm = rot(sub(ell(x, y, R + tube, R * k + tube), ell(x, y, R - tube, max(0.003, R * k - tube * 0.7))), tilt, x, y)
    sp = rot(rect(x - R, y - tube * 0.2, x + R, y + tube * 0.2), tilt, x, y)
    thin(cv, sp, darken(col, 0.3), sh=0, ol=0.3, ow=0.004)
    cv.shape(rm, col, bevel=tube * 0.7, depth=1.4, gloss=0.5, shadow=0, outline=0.5, ow=0.005)
    cv.add(win, rm * rot(band(y + R * k * 0.4, y + R * k + tube), tilt, x, y) * 0.5)


def mini_sphere(cv, x, y, r, col='#dfe3ea', win='#ffe2a0', light=(-0.6, -0.65)):
    ball(cv, x, y, r, col, light, 0.1)
    cv.add(win, band(y - r * 0.12, y + r * 0.12) * ell(x, y, r * 0.96) * 0.85)


def person(cx, base, s, ang=0.0):
    m = K.figure(cx, base, s)
    return rot(m, ang, cx, base - s * 0.5) if ang else m


def floater(cx, cy, s, ang=0.0, arms=1.0):
    """Mask of a floating person, arms spread, centred at (cx, cy); s = height."""
    head = ell(cx, cy - s * 0.38, s * 0.1)
    body = poly([(cx - s * 0.12, cy - s * 0.26), (cx + s * 0.12, cy - s * 0.26), (cx + s * 0.09, cy + s * 0.08), (cx - s * 0.09, cy + s * 0.08)])
    legs = union(line([(cx - s * 0.05, cy + s * 0.06), (cx - s * 0.14, cy + s * 0.48)], s * 0.09),
                 line([(cx + s * 0.05, cy + s * 0.06), (cx + s * 0.16, cy + s * 0.44)], s * 0.09))
    armm = union(line([(cx - s * 0.1, cy - s * 0.22), (cx - s * 0.36, cy - s * (0.22 + 0.2 * arms))], s * 0.075),
                 line([(cx + s * 0.1, cy - s * 0.22), (cx + s * 0.36, cy - s * (0.22 + 0.2 * arms))], s * 0.075))
    m = union(head, body, legs, armm)
    return rot(m, ang, cx, cy) if ang else m


# ============================================================== 1. The Great Lightsail Regatta
TEAM = ['#e8402c', '#2c8ae8', '#f0c020', '#30c060', '#c050e0', '#ff8a20']


def _sail(cv, cx, cy, s, ang, team, kind='square', tilt=0.55, trail=(-1.0, 0.75)):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)

    def P(u, v):
        u, v = u * s, v * s * tilt
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)
    base = [(-1, -1), (1, -1), (1, 1), (-1, 1)] if kind == 'square' else [(0, -1.3), (1.05, 0), (0, 1.3), (-1.05, 0)]
    # motion trail behind the sail
    tx, ty = trail
    tm = poly([P(*base[0]), P(*base[2]), (cx + tx * s * 2.6, cy + ty * s * 2.6)], soft=2.0)
    cv.add(lighten(team, 0.5), blur(tm, s * 0.25) * 0.12)
    m = poly([P(u, v) for (u, v) in base])
    cv.shape(m, agrad('#ffffff', '#98a2b2', (ang + 230) % 360), bevel=0.006, gloss=0.5, shadow=0, outline=0.55, grad=0, ow=0.006)
    # foil sheen: a soft diagonal band of reflected sunlight
    lu = (XN - cx) * ca + (YN - cy) * sa
    lv = -(XN - cx) * sa + (YN - cy) * ca
    sheen = np.clip(1 - np.abs(lu * 0.8 - lv / tilt * 0.6 - s * 0.25) / (s * 0.35), 0, 1) ** 2
    cv.add('#fff6d8', sheen * m * 0.55)
    inner = poly([P(u * 0.84, v * 0.84) for (u, v) in base])
    cv.over(team, sub(m, inner) * 0.95)
    # rigging to the craft at the centre
    rig = segs([[P(u * 0.3, v * 0.3), (cx, cy)] for (u, v) in base], max(0.002, s * 0.008), soft=0.8)
    cv.over('#5a606a', rig * 0.5)
    cv.glow(ell(cx, cy, s * 0.06), '#fff0c0', s * 0.12, 0.7)
    ball(cv, cx, cy, max(0.008, s * 0.07), '#c8ccd4', (0.6, -0.6), 0.25, ol=0.5)
    return m


def _spectators(cv, y0=0.885):
    rg = np.random.default_rng(77)
    cv.shape(band(y0 + 0.035, 1.05), vgrad('#3a3a48', '#14141c', y0, 1.0), bevel=0.006, gloss=0.2, shadow=0, outline=0.5)
    # railing, then the spectators in front of it (we see their backs), cheering
    cv.shape(rect(XMIN - 0.1, y0 + 0.022, XMAX + 0.1, y0 + 0.034), '#9aa2ae', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5)
    x = XMIN - 0.02
    j = 0
    while x < XMAX + 0.02:
        if 0.12 < x < 0.50 and rg.random() < 0.6:
            x += 0.05
            continue
        s = 0.11 + 0.05 * rg.random()
        b = 1.02
        shirt = mix(TEAM[j % len(TEAM)], '#202028', 0.45)
        body = poly([(x - s * 0.3, b), (x - s * 0.26, b - s * 0.62), (x + s * 0.26, b - s * 0.62), (x + s * 0.3, b)])
        arm = Z()
        if rg.random() < 0.55:
            sg = 1 if rg.random() < 0.5 else -1
            arm = line([(x + sg * s * 0.2, b - s * 0.58), (x + sg * s * 0.32, b - s * 1.15)], s * 0.09)
        m = union(body, arm, ell(x, b - s * 0.78, s * 0.14, s * 0.16))
        cv.shape(m, shirt, bevel=0.006, gloss=0.2, shadow=0.2, outline=0.6, grad=0)
        cv.over('#2a1e18', ell(x, b - s * 0.80, s * 0.14, s * 0.15) * 0.9)
        cv.add('#ffd890', sub(m, shift(m, -0.005, 0.005)) * 0.6)
        x += 0.05 + 0.04 * rg.random()
        j += 1
    for i, px in enumerate(np.arange(XMIN + 0.05, XMAX, 0.17)):
        top = y0 - 0.07 - 0.02 * (i % 2)
        thin(cv, line([(px, y0 + 0.03), (px, top)], 0.006), '#c0c6d0', sh=0, ol=0.4, ow=0.004)
        fl = poly([(px, top), (px + 0.07, top + 0.022 + 0.006 * (i % 3)), (px, top + 0.045)])
        cv.shape(fl, TEAM[i % len(TEAM)], bevel=0.005, gloss=0.4, shadow=0, outline=0.45, ow=0.004)


@reg
def hz_great_lightsail_regatta():
    cv = Canvas(6101)
    space_bg(cv, '#010208', '#070a18', 70, neb='#1a1430', nk=0.3)
    sx, sy = 0.84, 0.17
    K.rays(cv, sx, sy, '#fff0b0', n=14, strength=0.16, length=0.9)
    sun(cv, sx, sy, 0.075, '#fffef4', '#ffc040', 0.16, 1.1)
    K.planet(cv, 0.60, 0.13, 0.022, 'venus', light=(0.75, 0.2))
    sails = [(0.56, 0.43, 0.14, -32, TEAM[1], 'square'), (0.72, 0.29, 0.07, -28, TEAM[2], 'diamond'),
             (0.31, 0.66, 0.24, -36, TEAM[0], 'diamond')]
    if WIDE:
        sails = [(1.18, 0.33, 0.055, -24, TEAM[3], 'square'), (-0.04, 0.32, 0.075, -30, TEAM[4], 'square'),
                 (1.08, 0.58, 0.10, -30, TEAM[5], 'diamond')] + sails[:2] + [(-0.13, 0.66, 0.15, -34, TEAM[3], 'square')] + sails[2:]
    for (x, y, s, a, t, k) in sails:
        _sail(cv, x, y, s, a, t, k)
    if WIDE:
        _spectators(cv, 0.86)
    return fin(cv, 'gold', 'gold')


# ============================================================== 2. The Droplet Curtain
def _heat(t):
    """Colour array for a cooling droplet: t = 0 at the spray bar (white-hot orange) .. 1 (dark red)."""
    stops = [(0.0, C('#fff0a0')), (0.18, C('#ffa030')), (0.5, C('#e8401a')), (0.8, C('#8a1a0c')), (1.0, C('#3a0a06'))]
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,), np.float32)
    for (a, ca), (b, cb) in zip(stops[:-1], stops[1:]):
        k = np.clip((t - a) / (b - a), 0, 1)[..., None]
        sel = ((t >= a) & (t <= b))[..., None]
        out = np.where(sel, ca * (1 - k) + cb * k, out)
    return out


def _curtain(cv, x0t, x1t, yt, x0b, x1b, yb, rows=44, cols=34, r=0.0055, seed=3):
    rg = np.random.default_rng(seed)
    es = []
    for j in range(rows):
        t = (j + 0.5) / rows
        y = yt + (yb - yt) * t ** 1.25
        xa, xb = x0t + (x0b - x0t) * t, x1t + (x1b - x1t) * t
        rr = r * (1 - 0.5 * t)
        for i in range(cols):
            x = xa + (xb - xa) * (i + 0.5 + (rg.random() - 0.5) * 0.7) / cols
            yy = y + (rg.random() - 0.5) * (yb - yt) / rows * 0.8
            es.append((x, yy, rr, rr * 1.7))
    dm = ells(es, soft=0.8)
    sheet = poly([(x0t, yt), (x1t, yt), (x1b, yb), (x0b, yb)], soft=3.0)
    t = (YN - yt) / (yb - yt)
    col = _heat(t * 1.05)
    fade = np.clip(1.1 - t * 0.95, 0.12, 1)
    cv.add(col, blur(sheet, 0.025) * 0.38 * fade)
    cv.add(col, blur(dm, 0.005) * 1.0 * fade)
    cv.over(np.clip(col * 1.25 + 0.15 * (1 - t[..., None]), 0, 1), dm * np.clip(1.15 - t * 0.75, 0, 1))
    return sheet


@reg
def hz_droplet_curtain():
    cv = Canvas(6102)
    space_bg(cv, '#020104', '#0a0408', 45)
    if WIDE:
        # the habitat's industrial end cap on the left, and a distant sister habitat with its own curtain on the right
        cv.shape(rect(XMIN - 0.2, 0.08, -0.12, 0.86), vgrad('#5a5e66', '#1e2026', 0.08, 0.86), bevel=0.03, gloss=0.3, outline=0.6)
        cap = ell(-0.12, 0.47, 0.085, 0.39)
        cv.shape(cap, rgrad(-0.16, 0.3, 0.5, '#6a6e78', '#22242a'), bevel=0.03, gloss=0.3, outline=0.6)
        for k in (0.75, 0.5):
            cv.mul(ring(-0.12, 0.47, 0.085 * k, 0.39 * k, 0.006) * cap, 0.45)
        wins = []
        for j in range(9):
            y = 0.18 + j * 0.065
            h = 0.39 * math.sqrt(max(0, 1 - ((y - 0.47) / 0.39) ** 2))
            for i in range(3):
                x = -0.17 + i * 0.035
                if abs(x + 0.12) < 0.08 * h / 0.39 and (i + j) % 4 != 1:
                    wins.append((x, y, x + 0.018, y + 0.026))
        wm = polys([[(a, b), (c, b), (c, d), (a, d)] for (a, b, c, d) in wins])
        cv.glow(wm, '#ff8a2c', 0.02, 0.8)
        cv.over('#ffc070', wm)
        cv.shape(line([(-0.10, 0.47), (0.18, 0.16)], 0.02), '#3c3e46', bevel=0.008, gloss=0.4, shadow=0, outline=0.6)
        cv.shape(line([(-0.08, 0.80), (0.36, 0.86)], 0.018), '#3c3e46', bevel=0.008, gloss=0.4, shadow=0, outline=0.6)
        ball(cv, -0.10, 0.47, 0.03, '#6a6e78', amb=0.2)
        # distant sister habitat
        mini_cyl(cv, 1.14, 0.36, 0.20, 0.06, 12, col='#9aa0aa', win='#ffb060')
        _curtain(cv, 1.06, 1.20, 0.43, 1.05, 1.22, 0.70, rows=16, cols=12, r=0.003, seed=9)
        cv.shape(ring(1.135, 0.71, 0.09, 0.016, 0.008) * band(0.71, 1), '#3a3c44', bevel=0.003, shadow=0, outline=0.5)
    # spray bar ring (back half), curtain, front half, catcher
    rx, ry, ty = 0.31, 0.055, 0.15
    rm = ring(0.5, ty, rx, ry, 0.03)
    cv.shape(rm * band(-1, ty), '#26282e', bevel=0.01, gloss=0.3, shadow=0, outline=0.6)
    if WIDE:
        _curtain(cv, 0.20, 0.80, ty + 0.03, 0.39, 0.61, 0.83, rows=60, cols=46, r=0.0048)
    else:
        _curtain(cv, 0.20, 0.80, ty + 0.03, 0.39, 0.61, 0.83, rows=22, cols=15, r=0.011)
    cv.shape(rm * band(ty, 1), '#3a3d45', bevel=0.012, gloss=0.5, shadow=0, outline=0.6)
    noz = ells([(0.5 + (i - 8) * 0.04, ty + ry + 0.012, 0.006, 0.006) for i in range(17) if abs(i - 8) * 0.04 < 0.29])
    cv.glow(noz, '#ffd070', 0.012, 0.9)
    cv.add('#fff4c0', noz)
    # curved collector trough at the bottom
    cy, crx, cry = 0.83, 0.15, 0.03
    trough = sub(ell(0.5, cy, crx, cry + 0.035), ell(0.5, cy - 0.015, crx - 0.015, cry)) * band(cy - 0.005, 1)
    cv.glow(ell(0.5, cy + 0.01, crx * 0.9, 0.02), '#c02a10', 0.04, 0.6)
    cv.shape(trough, vgrad('#4a4c54', '#1a1a20', cy, cy + 0.13), bevel=0.016, gloss=0.4, shadow=0, outline=0.6)
    cv.add('#ff6a2a', sub(ell(0.5, cy - 0.015, crx - 0.015, cry), ell(0.5, cy - 0.025, crx - 0.015, cry)) * band(cy - 0.01, 1) * 0.6)
    return fin(cv, 'gold', 'gold')


# ============================================================== 3. Bubbleworld
def _mirror(cv, x, y, rx, ry, ang, fx, fy, k=1.0):
    """Giant concave mirror at (x, y) throwing a beam of focused sunlight onto (fx, fy)."""
    dx, dy = fx - x, fy - y
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    w = max(rx, ry) * 0.75
    bm = poly([(x + nx * w, y + ny * w), (fx + nx * 0.01, fy + ny * 0.01), (fx - nx * 0.01, fy - ny * 0.01), (x - nx * w, y - ny * w)], soft=2.0)
    cv.add('#fff2c8', blur(bm, 0.015) * 0.42 * k)
    cv.add('#ffffff', blur(poly([(x + nx * w * 0.3, y + ny * w * 0.3), (fx, fy), (x - nx * w * 0.3, y - ny * w * 0.3)]), 0.006) * 0.3 * k)
    back = poly(rell(x + 0.012, y + 0.012, rx, ry, ang))
    cv.shape(back, '#2a2c32', bevel=0.006, gloss=0.2, shadow=0, outline=0.6)
    face = poly(rell(x, y, rx * 0.94, ry * 0.94, ang))
    cv.shape(face, rgrad(x - rx * 0.3, y - ry * 0.3, max(rx, ry) * 1.3, '#ffffff', '#8a94a6'), bevel=max(rx, ry) * 0.25, depth=-1.0,
             gloss=0.6, shadow=0, outline=0.4, grad=0)
    cv.add('#fffbe8', poly(rell(x - rx * 0.15, y - ry * 0.2, rx * 0.35, ry * 0.25, ang), soft=4.0) * 0.6)
    ribs = segs([rell(x, y, rx * f, ry * f, ang, 40) for f in (0.5, 0.75)], 0.003)
    cv.mul(ribs * face, 0.18)


@reg
def hz_bubbleworld():
    cv = Canvas(6103)
    space_bg(cv, '#030202', '#0e0806', 60, neb='#2a140a', nk=0.25)
    fx, fy = 0.64, 0.40
    if WIDE:
        # finished bubbleworld, far away, and scattered asteroids
        bx, by = 1.10, 0.20
        cv.shape(poly(rell(bx, by, 0.10, 0.055, -8)), sph('#b8bec8', bx, by, 0.10, (-0.6, -0.65), 0.08, 0.8, 30), bevel=0.01, gloss=0.6, shadow=0, outline=0.5, grad=0)
        wb = poly(rell(bx, by + 0.004, 0.096, 0.010, -8)) * poly(rell(bx, by, 0.10, 0.055, -8))
        cv.glow(wb, '#ffd890', 0.012, 0.7)
        cv.over('#ffe6a8', wb * 0.95)
        cv.add('#c8d8ff', blur(poly(rell(bx, by, 0.13, 0.07, -8)), 0.01) * 0.08)
        for (x, y, r, sd) in ((-0.18, 0.62, 0.05, 11), (-0.06, 0.88, 0.035, 12), (1.20, 0.86, 0.04, 13), (1.02, 0.66, 0.025, 14), (-0.20, 0.14, 0.025, 15)):
            rock(cv, x, y, r, sd, '#4a4440', craters=2)
        _mirror(cv, -0.10, 0.30, 0.07, 0.15, 25, fx, fy, 0.9)
        _mirror(cv, 1.08, 0.74, 0.08, 0.13, -40, fx, fy, 0.9)
    # asteroid, half melted
    ax, ay = 0.36, 0.67
    am = rock(cv, ax, ay, 0.21, 31, '#6a625a', light=(0.55, -0.7), k=0.2, craters=5, amb=0.22)
    cv.add('#ff7a30', am * rad(0.55, 0.50, 0.30, 1.6) * 0.55)
    melt = ell(0.50, 0.55, 0.13, 0.10, soft=6.0) * am
    cv.add('#ff5a10', blur(melt, 0.02) * 0.9)
    cv.over(_heat(np.clip(1 - rad(0.52, 0.52, 0.16, 1.0), 0, 1) * 0.6 + 0.2), melt * 0.8)
    # glowing neck where the molten metal balloons out of the rock
    neck = poly(rell(0.53, 0.52, 0.10, 0.065, 32))
    cv.glow(neck, '#ff8a30', 0.03, 0.8)
    cv.shape(neck, sph(_heat(np.clip(rad(0.53, 0.52, 0.12, 1.0), 0, 1) * -0.5 + 0.55), 0.53, 0.52, 0.11, (0.55, -0.7), 0.6, 0.2, 10),
             bevel=0.02, gloss=0.3, shadow=0, outline=0.3, grad=0)
    # the molten metal bubble swelling out to the upper right
    bub = poly(rell(fx - 0.02, fy + 0.02, 0.20, 0.14, 32))
    cv.glow(bub, '#ff7a20', 0.08, 1.0)
    t = np.clip(np.sqrt((XN - fx) ** 2 + (YN - fy) ** 2) / 0.22, 0, 1)
    bcol = _heat(t * 0.55 + 0.03)
    cv.shape(bub, sph(bcol, fx - 0.02, fy + 0.02, 0.21, (0.55, -0.7), 0.75, 0.5, 16), bevel=0.04, depth=1.2, gloss=0.5, shadow=0, outline=0.45, grad=0)
    cv.add('#ffffff', poly(rell(fx + 0.04, fy - 0.05, 0.07, 0.025, 32), soft=4.0) * 0.55)
    cv.add('#fff8d0', rad(fx + 0.02, fy - 0.01, 0.06, 2.0) * 0.8)
    # steam bursting from the neck
    for (x, y, s, d) in ((0.46, 0.53, 0.07, (-0.04, -0.04)), (0.58, 0.62, 0.06, (0.05, 0.03))):
        K.puff(cv, x, y, s, n=3, col='#e0d8d0', drift=d, a=0.32)
    _mirror(cv, 0.84, 0.15, 0.09, 0.13, -30, fx + 0.01, fy - 0.01, 1.0)
    return fin(cv, 'gold', 'gold')


# ============================================================== 4. Ceres Megasatellite
def _disc_local(cx, cy, rx, ry, ang):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    du, dv = XN - cx, YN - cy
    return (du * ca - dv * sa) / rx, (du * sa + dv * ca) / ry


@reg
def hz_ceres_megasatellite():
    cv = Canvas(6104)
    space_bg(cv, '#010205', '#080a10', 75)
    if WIDE:
        sun(cv, -0.15, 0.10, 0.022, '#fffef0', '#ffe0a0', 0.07, 0.9)
        glint(cv, -0.15, 0.10, 0.09, '#fff8e0')
    # Ceres: dark grey cratered globe below
    cxp, cyp, rp = 0.5, 1.40, 0.76
    lp = (-0.55, -0.8)
    K.planet(cv, cxp, cyp, rp, 'rock', light=lp, base='#4c4a46', craters=0)
    disc_p = ell(cxp, cyp, rp, soft=1.0)
    rg = np.random.default_rng(41)
    cr = []
    for _ in range(int(26 * (XMAX - XMIN))):
        x = randx(rg)
        top = cyp - math.sqrt(max(0.0, rp * rp - (x - cxp) ** 2))
        y = top + 0.015 + rg.random() * (1.0 - top)
        dep = np.clip((y - top) / 0.25, 0.15, 1.0)
        r = 0.012 + 0.04 * rg.random() ** 2
        cr.append((x, y, r, r * 0.45 * dep))
    cm = ells(cr, soft=1.0) * disc_p
    cv.mul(cm, 0.32)
    cv.add('#ffffff', sub(shift(cm, 0.0, 0.006), cm) * disc_p * 0.16)
    sp = ells([(0.63, 0.80, 0.012, 0.004), (0.645, 0.805, 0.006, 0.0025), (0.30, 0.86, 0.008, 0.003)], soft=1.0)
    cv.glow(sp, '#f4f8ff', 0.008, 0.6)
    cv.add('#ffffff', sp)
    # space elevator cable with a climber
    foot, top_ = (0.47, 0.70), (0.50, 0.34)
    cv.glow(line([foot, top_], 0.003), '#c8d8ff', 0.006, 0.3)
    thin(cv, line([foot, top_], 0.0045), '#d8dee8', sh=0, ol=0.35, ow=0.003)
    ball(cv, 0.484, 0.53, 0.008, '#e8ecf0', amb=0.3, ol=0.4)
    cv.add('#ffe0a0', ell(0.484, 0.53, 0.003, soft=1.0))
    # the disc of parallel cylinders
    cx, cy, rx, ry, ang = 0.50, 0.32, 0.44, 0.135, -5
    if WIDE:
        rx, ry = 0.56, 0.16
    cv.shape(poly(rell(cx, cy + 0.02, rx, ry, ang)), '#262a32', bevel=0.006, gloss=0.2, shadow=0, outline=0.6)
    dm = poly(rell(cx, cy, rx, ry, ang))
    p, q = _disc_local(cx, cy, rx, ry, ang)
    b = math.radians(32)
    s = p * math.cos(b) + q * math.sin(b)
    t = -p * math.sin(b) + q * math.cos(b)
    N = 34 if WIDE else 24
    tt = (t + 1.2) * N / 2.4
    idx = np.floor(tt)
    fr = tt - idx
    sl = (s + 0.11 * (idx % 3)) / 0.34
    fs = sl - np.floor(sl)
    body = smooth(fr, 0.08, 0.16) * smooth(1 - fr, 0.08, 0.16) * smooth(fs, 0.03, 0.07) * smooth(1 - fs, 0.03, 0.07)
    shade = 0.28 + 0.8 * np.sin(np.pi * np.clip(fr, 0, 1)) ** 0.6 * (1.15 - 0.6 * fr)
    hl = np.exp(-((fr - 0.3) / 0.06) ** 2) * 0.45
    tone = 0.85 + 0.3 * smooth(-(p + q), -1.2, 1.2)
    cyl = C('#b4bac4') * (shade * tone)[..., None] + hl[..., None]
    frame = C('#30343c') * (1 + 0.6 * np.exp(-((fr - 0.0) / 0.03) ** 2))[..., None]
    col = cyl * body[..., None] + frame * (1 - body[..., None])
    cv.over(np.clip(col, 0, 1), dm)
    cv.over('#0c0e12', ring(cx, cy, rx, ry, 0.004) * 0 + sub(dm, poly(rell(cx, cy, rx - 0.008, ry - 0.005, ang))) * 0.6)
    # window glints scattered over the habitats
    gl = []
    for _ in range(int(140 * (rx / 0.44))):
        a, rr = rg.random() * 6.283, math.sqrt(rg.random()) * 0.92
        u, v = rr * math.cos(a) * rx, rr * math.sin(a) * ry
        aa = math.radians(ang)
        gl.append((cx + u * math.cos(aa) + v * math.sin(aa), cy - u * math.sin(aa) + v * math.cos(aa), 0.0035, 0.0025))
    gm = ells(gl, soft=0.8) * dm
    cv.glow(gm, '#ffe0a0', 0.006, 0.5)
    cv.add('#fff4d0', gm * 0.9)
    cv.add('#ffffff', poly(rell(cx - rx * 0.35, cy - ry * 0.3, rx * 0.25, ry * 0.18, ang), soft=6.0) * dm * 0.18)
    glint(cv, cx - rx * 0.55, cy - ry * 0.35, 0.05, '#fffbe8')
    if WIDE:
        for (x, y) in ((0.12, 0.56), (0.86, 0.12), (1.05, 0.45), (-0.08, 0.40)):
            ball(cv, x, y, 0.005, '#d0d6de', amb=0.3, ol=0.3)
            cv.add('#9fd8ff', blur(line([(x + 0.006, y), (x + 0.04, y + 0.008)], 0.004), 0.003) * 0.6)
    return fin(cv, 'gold', 'gold')


# ============================================================== 5. Monument to the First Billion
def cyl_cast(cam=(0.0, -0.7), f=0.55, vx=0.5, vy=0.42, L=8.0):
    """Cast the inside of a cylinder (radius 1, axis along the view) from camera offset cam=(x, y) (y up)."""
    u = XN - vx
    v = vy - YN
    ox, oy = cam
    a2 = u * u + v * v + 1e-6
    b = 2 * (ox * u + oy * v)
    c = ox * ox + oy * oy - 1.0
    t = (-b + np.sqrt(np.maximum(b * b - 4 * a2 * c, 0))) / (2 * a2)
    z = t * f
    capm = (z > L).astype(np.float32)
    t = np.where(z > L, L / f, t)
    x = ox + t * u
    y = oy + t * v
    z = np.minimum(z, L)
    phi = np.degrees(np.arctan2(y, x))
    dist = t * np.sqrt(a2 + f * f)
    return dict(phi=phi, z=z, cap=blur(capm, 0.002), dist=dist, vx=vx, vy=vy, f=f, cam=cam)


def ptex(rng, g, nphi=40, nz=30, zs=2.0, sm=1.0):
    G = ndi.gaussian_filter(rng.random((nz, nphi)).astype(np.float32), sm, mode='wrap')
    G = (G - G.min()) / (G.max() - G.min() + 1e-6)
    zc = np.clip(g['z'] * zs, 0, nz - 1.001)
    pc = (g['phi'] + 180.0) / 360.0 * nphi
    return ndi.map_coordinates(G, [zc, pc], order=1, mode='wrap').astype(np.float32)


def phiband(phi, a0, a1, soft=3.0):
    d = (phi - a0) % 360.0
    w = (a1 - a0) % 360.0
    return np.clip(np.minimum(d, w - d) / soft + 0.5, 0, 1).astype(np.float32)


def cyl_interior(cv, g, land=('#3e7a34', '#7aa848', '#b8b860'), win='#d8ecf6', haze_c='#eef0e6', hk=2.2, hmax=0.9,
                 lands=((-130, -50), (-10, 70), (110, 190))):
    """Paint the inside-out landscape of a cylinder habitat: land strips with fields and towns, window strips between."""
    phi, z = g['phi'], g['z']
    t1 = ptex(cv.rng, g, 36, 30, 2.0, 1.0)
    t2 = ptex(cv.rng, g, 90, 70, 6.0, 0.7)
    t3 = ptex(cv.rng, g, 120, 90, 9.0, 0.6)
    c0, c1, c2 = C(land[0]), C(land[1]), C(land[2])
    k1 = smooth(t1, 0.35, 0.65)[..., None]
    col = c0 * (1 - k1) + c1 * k1
    k2 = (smooth(t2, 0.62, 0.7))[..., None]
    col = col * (1 - k2 * 0.7) + c2 * k2 * 0.7
    hsh = (np.floor(phi / 4.0) * 7 + np.floor(z * 5.0) * 13) % 5
    col = col * (0.80 + 0.3 * t3[..., None]) * (0.92 + 0.04 * hsh[..., None])
    town = smooth(t3, 0.72, 0.78) * smooth(t1, 0.40, 0.55)
    col = col * (1 - town[..., None] * 0.8) + C('#f2ece0') * town[..., None] * 0.8
    riv = smooth(2.2 - np.abs(phi + 90 - 9 * np.sin(z * 2.6)), 0.0, 0.8) * (phi < 0)
    col = col * (1 - riv[..., None]) + C('#6aa8d8') * riv[..., None]
    landm = Z()
    for (a0, a1) in lands:
        landm = np.maximum(landm, phiband(phi, a0, a1, 1.5))
    rim = np.clip(1 - np.abs(z * 3 % 1 - 0.5) / 0.04, 0, 1) * 0
    wcol = C(win) * (0.9 + 0.1 * np.cos(np.radians(phi * 45)))[..., None]
    out = col * landm[..., None] + wcol * (1 - landm[..., None])
    h = hmax * (1 - np.exp(-g['dist'] / hk))
    out = out * (1 - h[..., None]) + C(haze_c) * h[..., None]
    out = out * (1 - g['cap'][..., None]) + C('#fffaf0') * g['cap'][..., None]
    cv.fill(np.clip(out + rim[..., None], 0, 1))
    return landm


@reg
def hz_monument_to_the_first_billion():
    cv = Canvas(6105)
    g = cyl_cast(cam=(0.0, -0.55), f=0.40, vx=0.5, vy=0.60, L=7.0)
    cyl_interior(cv, g, land=('#2f6a2c', '#7aaa44', '#d0c068'), win='#dcecf4', haze_c='#f2f0e4', hk=3.6, hmax=0.82)
    cv.glow(ell(0.5, 0.60, 0.03), '#fff6d8', 0.08, 0.6)
    # the axial sun line
    x1, y1 = 0.5, -0.1
    m = poly([(0.498, 0.60), (0.502, 0.60), (0.507, y1), (0.493, y1)], soft=1.0)
    cv.glow(m, '#fff0c8', 0.02, 0.5)
    cv.add('#fffbe8', m * 0.8)
    # monumental ring of foamed-glass panels, seen slightly from the side
    cx, cy, rx, ry, ang = 0.5, 0.48, 0.30, 0.37, -8
    cv.mul(blur(poly(rell(cx + 0.02, cy + 0.03, rx + 0.03, ry + 0.03, ang)) - poly(rell(cx + 0.02, cy + 0.03, rx - 0.05, ry - 0.05, ang)), 0.02), 0.25)
    inner_side = sub(poly(rell(cx + 0.012, cy + 0.006, rx - 0.045, ry - 0.045, ang)), poly(rell(cx, cy, rx - 0.055, ry - 0.055, ang)))
    outer = poly(rell(cx, cy, rx, ry, ang))
    hole = poly(rell(cx, cy, rx - 0.055, ry - 0.055, ang))
    rm = sub(outer, hole)
    lu, lv = _disc_local(cx, cy, 1.0, 1.0, ang)
    th = np.degrees(np.arctan2(lv / ry, lu / rx))
    pan = np.clip(np.abs(((th + 7.5) % 15.0) - 7.5) / 0.8, 0, 1)
    frost = noise(cv.rng, 140, 1)
    pearl = agrad('#fffdf4', '#c8c0b0', 50) * (0.92 + 0.12 * frost[..., None])
    cv.shape(rm, pearl, bevel=0.022, depth=1.2, gloss=0.6, shadow=0.0, outline=0.5, grad=0)
    cv.over('#b8955a', inner_side * 0.75)
    cv.mul((1 - pan) * rm, 0.35)
    cv.add('#fff2c0', np.clip((frost - 0.62) * 6, 0, 1) * rm * smooth(-(XN - cx) - (YN - cy), -0.2, 0.3) * 0.7)
    for (rr, a) in ((0.0, 0.85), (-0.055, 0.85)):
        cv.over('#e6c46a', ring(cx, cy, rx + rr, ry + rr, 0.004) * 0 + segs([rell(cx, cy, rx + rr, ry + rr, ang, 72)], 0.005) * a)
    # the single floating figure at the centre
    fm = floater(0.5, 0.49, 0.16, 12)
    cv.glow(fm, '#fff0c0', 0.03, 0.5)
    cv.shape(fm, '#f6eedc', bevel=0.012, gloss=0.4, shadow=0.0, outline=0.6, ow=0.008)
    if WIDE:
        # families floating along the ring, a child pointing at a highlighted name
        hx, hy = rell(cx, cy, rx - 0.027, ry - 0.027, ang, 12, -40, -40)[0]
        cv.glow(ell(hx, hy, 0.02), '#fff4a0', 0.04, 0.9)
        cv.add('#ffffff', ell(hx, hy, 0.01, soft=2.0))
        people = [(0.84, 0.36, 0.09, -30, '#7aa0d0'), (0.92, 0.44, 0.065, -15, '#e0a060'), (0.88, 0.25, 0.05, 20, '#e86a6a'),
                  (0.13, 0.62, 0.10, 25, '#9ac890'), (0.07, 0.72, 0.07, 40, '#d8b0e0'), (0.17, 0.30, 0.06, -20, '#f0d070'),
                  (-0.12, 0.50, 0.09, 10, '#88b8c8'), (1.12, 0.70, 0.08, -25, '#c89070'), (1.16, 0.22, 0.06, 15, '#a0c0a0')]
        for (x, y, s, a, c) in people:
            pm = floater(x, y, s * 1.35, a, arms=0.6)
            cv.shape(pm, c, bevel=0.008, gloss=0.4, shadow=0.0, outline=0.6, ow=0.006)
    return fin(cv, 'gold', 'gold')


# ============================================================== 6. The Sunlight Commons
def _hexpts(x, y, r, sy=0.62):
    return [(x + r * math.cos(math.radians(60 * i + 30)), y + r * sy * math.sin(math.radians(60 * i + 30))) for i in range(6)]


@reg
def hz_sunlight_commons():
    cv = Canvas(6106)
    space_bg(cv, '#03050e', '#0b1838', 55, neb='#10204a', nk=0.25)
    sun(cv, 0.5, -0.05, 0.12, '#fffef6', '#ffc84a', 0.22, 1.2)
    K.rays(cv, 0.5, -0.05, '#ffe8a0', n=18, strength=0.14, length=1.1)
    cx, cy = 0.5, 0.46
    RX, RY = (0.86 if WIDE else 0.43), 0.17
    rg = np.random.default_rng(66)
    hr = 0.042
    cells = []
    for j in range(-6, 7):
        for i in range(-30, 31):
            x = cx + (i + 0.5 * (j % 2)) * hr * 1.732
            y = cy + j * hr * 1.5 * 0.62
            if ((x - cx) / RX) ** 2 + ((y - cy) / RY) ** 2 < 1 and not (abs(x - cx) < 0.13 and abs(y - cy) < 0.08):
                cells.append((x, y))
    # soft sunlight on the lattice
    cv.add('#ffd870', blur(ell(cx, cy, RX, RY), 0.04) * 0.15)
    # perspective: cells further back (higher) are smaller
    def persp(x, y):
        k = 0.75 + (y - cy) * 1.6
        return cx + (x - cx) * (0.9 + 0.25 * (y - cy) / RY * 0.4), y, k
    hexes = [persp(x, y) for (x, y) in cells]
    frame = polys([_hexpts(x, y, hr * k * 1.02) for (x, y, k) in hexes])
    cv.shape(frame, '#3a3020', bevel=0.003, gloss=0.3, shadow=0, outline=0.5, grad=0, ow=0.004)
    mir_bright, mir_mid, mir_dim = [], [], []
    for (x, y, k) in hexes:
        r_ = rg.random()
        pts = _hexpts(x, y, hr * k * 0.80)
        (mir_bright if r_ < 0.3 else (mir_mid if r_ < 0.7 else mir_dim)).append(pts)
    for lst, c0, c1, gl in ((mir_dim, '#8a7a58', '#2a2418', 0.3), (mir_mid, '#e8d49a', '#6a5a38', 0.5), (mir_bright, '#fffbe4', '#e8b848', 0.8)):
        mm = polys(lst)
        cv.shape(mm, agrad(c0, c1, 60), bevel=0.004, gloss=gl, shadow=0, outline=0.3, grad=0, ow=0.003)
    mb = polys(mir_bright)
    cv.glow(mb, '#ffd060', 0.008, 0.45)
    # habitats of the swarm, each fed by its own beam
    habs = [(0.17, 0.80, 'sphere', 0.045), (0.38, 0.88, 'cyl', 0.05), (0.63, 0.86, 'wheel', 0.06), (0.85, 0.78, 'sphere', 0.035),
            (0.86, 0.20, 'cyl', 0.035)]
    if WIDE:
        habs += [(-0.12, 0.78, 'wheel', 0.055), (-0.02, 0.92, 'cyl', 0.05), (1.06, 0.90, 'sphere', 0.05), (1.17, 0.72, 'cyl', 0.04),
                 (-0.17, 0.24, 'sphere', 0.03), (1.15, 0.22, 'wheel', 0.04), (0.10, 0.18, 'wheel', 0.03)]
    beams = []
    for n, (hx, hy, kind, s) in enumerate(habs):
        src = min(cells, key=lambda c: (c[0] - (cx + (hx - cx) * 0.55)) ** 2 + (c[1] - cy - (0.06 if hy > cy else -0.06)) ** 2 * 4)
        beams.append([src, (hx, hy)])
    bm = segs(beams, 0.006, soft=1.0)
    cv.glow(bm, '#ffc040', 0.012, 0.6)
    cv.add('#fff0b0', bm * 0.8)
    # the domed hall of glass at the centre
    cv.glow(ell(cx, cy, 0.12, 0.08), '#ffd870', 0.07, 0.9)
    cv.shape(poly(rell(cx, cy + 0.04, 0.14, 0.042, 0)), '#6a5a3a', bevel=0.01, gloss=0.4, shadow=0.0, outline=0.6)
    dm = ell(cx, cy + 0.04, 0.11, 0.13) * band(-1, cy + 0.04)
    cv.shape(dm, rgrad(cx - 0.02, cy - 0.03, 0.12, '#fffbe8', '#e8a83a'), bevel=0.03, depth=1.4, gloss=0.8, shadow=0, outline=0.55, grad=0)
    ribs = segs([[(cx + 0.11 * k * math.cos(math.radians(a)), cy + 0.04 - 0.13 * math.sin(math.radians(a))) for a in range(0, 181, 10)]
                 for k in (0.4, 0.75)] + [[(cx, cy + 0.04), (cx, cy - 0.09)]], 0.004)
    cv.mul(ribs * dm, 0.3)
    cv.add('#ffffff', ell(cx - 0.03, cy - 0.03, 0.025, 0.015, soft=3.0) * 0.6)
    for (hx, hy, kind, s) in habs:
        if kind == 'sphere':
            mini_sphere(cv, hx, hy, s, light=(-0.2, -0.95))
        elif kind == 'wheel':
            mini_wheel(cv, hx, hy, s, tilt=8)
        else:
            mini_cyl(cv, hx, hy, s * 2.6, s * 0.75, 25)
        cv.glow(ell(hx, hy - s * 0.6, s * 0.4), '#ffd060', 0.02, 0.4)
    return fin(cv, 'gold', 'gold')


# ============================================================== 7. The Bernal Academy (National Wonder)
def _student(px, py, cx, cy, s):
    """Mask of a robed student whose head points towards (cx, cy) (zero gravity: everyone faces the centre)."""
    th = math.degrees(math.atan2(-(cx - px), -(cy - py)))
    return rot(X.figure(px, py, s), th, px, py)


@reg
def hz_bernal_academy():
    cv = Canvas(6107)
    if MODE == 'icon':
        # an open book whose pages curve up into a hollow sphere around a small star
        K.interior(cv, '#081028', '#22355f', 0.5, 0.42)
        K.stars(cv, 25)
        cx, cy, r = 0.5, 0.45, 0.30
        cv.glow(ell(cx, cy, r), '#ffe8b0', 0.05, 0.25)
        cv.shape(poly([(0.12, 0.80), (0.5, 0.86), (0.88, 0.80), (0.88, 0.90), (0.5, 0.95), (0.12, 0.90)]), '#7a3a22', bevel=0.014, gloss=0.3)
        for sg in (-1, 1):
            cv.shape(poly([(0.5, 0.86), (0.5 + sg * 0.36, 0.79), (0.5 + sg * 0.36, 0.86), (0.5, 0.92)]), '#efe2c2', bevel=0.012, gloss=0.2, shadow=0.15)
        ks = [1.0, 0.78, 0.55, 0.30]
        for i, k in enumerate(ks):
            lm = ell(cx, cy, r * k, r)
            col = mix('#f8eed6', '#c8a878', i / 4.0 * 0.0 + (0.15 if i % 2 else 0.0))
            cv.shape(lm, rgrad(cx - r * 0.3, cy - r * 0.4, r * 1.6, lighten(col, 0.2), darken(col, 0.3)), bevel=0.02, depth=1.0, gloss=0.3,
                     shadow=0.2 if i == 0 else 0.1, outline=0.5, grad=0)
        cv.mul(segs([rell(cx, cy, r, r * 0.22, 0, 40, 0, 180), rell(cx, cy, r * 0.88, r * 0.16, 0, 40, 0, 180)], 0.004), 0.25)
        cv.shape(poly([(0.47, 0.74), (0.53, 0.74), (0.55, 0.87), (0.45, 0.87)]), '#efe2c2', bevel=0.008, shadow=0, outline=0.4)
        cv.glow(ell(cx, cy, 0.05), '#fff2c0', 0.06, 1.0)
        cv.shape(star(cx, cy, 0.075, 4, 0.35), '#fffbe8', bevel=0.01, gloss=0.6, shadow=0, outline=0.3)
        return fin(cv, 'silver', 'silver')
    # splash: the spherical examination hall, seen from inside its glass shell
    space_bg(cv, '#03061a', '#0a1636', 70, neb='#14245a', nk=0.3)
    cx, cy, R = 0.5, 0.5, 0.47
    shell = ell(cx, cy, R, soft=1.0)
    # habitats of the swarm hanging outside, each with a bright window of listening students
    habs = [(-0.13, 0.25, 'wheel', 0.07), (-0.10, 0.74, 'cyl', 0.05), (1.12, 0.30, 'sphere', 0.06), (1.13, 0.76, 'wheel', 0.055),
            (0.24, 0.17, 'sphere', 0.03), (0.80, 0.84, 'cyl', 0.03), (0.86, 0.22, 'wheel', 0.035), (0.14, 0.70, 'sphere', 0.025)]
    for (hx, hy, kind, s) in habs:
        if kind == 'sphere':
            mini_sphere(cv, hx, hy, s)
        elif kind == 'wheel':
            mini_wheel(cv, hx, hy, s, tilt=10)
        else:
            mini_cyl(cv, hx, hy, s * 2.6, s * 0.75, 20)
        wx, wy = hx + s * 0.1, hy - s * 0.05
        wm = rect(wx - s * 0.32, wy - s * 0.2, wx + s * 0.32, wy + s * 0.2)
        cv.glow(wm, '#ffd890', s * 0.5, 0.8)
        cv.over('#fff0c0', wm)
        cv.over('#6a4a2a', ells([(wx - s * 0.15, wy + s * 0.06, s * 0.06, s * 0.1), (wx + s * 0.12, wy + s * 0.06, s * 0.06, s * 0.1)]) * 0.8)
    # warm interior light inside the shell, ivory-and-wood ribs
    cv.add('#ffe0a8', shell * rad(cx, cy, R, 0.9) * 0.55)
    cv.add('#c8a070', shell * 0.10)
    ribs = segs([rell(cx, cy, R * k, R, 0, 64) for k in (0.25, 0.55, 0.82)] +
                [rell(cx, cy + R * h, R * math.sqrt(1 - h * h), R * math.sqrt(1 - h * h) * 0.18, 0, 64) for h in (-0.62, 0.62)] +
                [[(cx, cy - R), (cx, cy + R)]], 0.009)
    cv.shape(ribs * shell, '#d8b884', bevel=0.004, gloss=0.4, shadow=0, outline=0.4, ow=0.005)
    cv.shape(ring(cx, cy, R, R, 0.022), agrad('#f4e4c4', '#8a6a44', 50), bevel=0.01, gloss=0.5, shadow=0.3, outline=0.6)
    cv.add('#ffffff', segs([rell(cx, cy, R * 0.93, R * 0.93, 0, 30, 200, 250)], 0.012, soft=3.0) * 0.25)
    # three rings of desks with students around the lecturer
    levels = [(-0.55, 9), (0.0, 12), (0.55, 9)]
    back, front = [], []
    for (h, n) in levels:
        ry0 = cy + R * h
        rxx = R * math.sqrt(1 - h * h) * 0.86
        ryy = rxx * 0.22
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (h > 0)) / n
            px, py = cx + rxx * math.cos(a), ry0 + ryy * math.sin(a)
            (front if math.sin(a) > 0 else back).append((px, py, h, math.sin(a)))
        cv.shape(segs([rell(cx, ry0, rxx, ryy, 0, 60, 180, 360)], 0.012), '#9a6a3a', bevel=0.004, gloss=0.3, shadow=0, outline=0.4, ow=0.005)
    robes = ['#e8dcc4', '#c8b896', '#d8d0c0', '#b8a888']

    def draw_people(lst, k):
        for j, (px, py, h, sn) in enumerate(lst):
            s = 0.075 + 0.03 * sn
            dk = 0.25 if sn < 0 else 0.0
            cv.shape(ell(px, py, s * 0.42, s * 0.12), darken('#8a5a30', dk), bevel=0.004, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
            cv.shape(_student(px, py, cx, cy, s), darken(robes[(j + k) % 4], dk), bevel=0.006, gloss=0.3, shadow=0, outline=0.55, ow=0.005)
    draw_people(back, 0)
    # the lecturer floating at the centre in a pool of light
    cv.glow(ell(cx, cy, 0.05), '#fff0c0', 0.10, 0.8)
    lm = floater(cx, cy, 0.14, 0, arms=-0.4)
    cv.shape(lm, '#f8f0e0', bevel=0.01, gloss=0.4, shadow=0, outline=0.6, ow=0.007)
    cv.shape(star(cx + 0.07, cy - 0.08, 0.028, 4, 0.35), '#fffbe0', bevel=0.006, gloss=0.6, shadow=0, outline=0.3)
    cv.glow(ell(cx + 0.07, cy - 0.08, 0.01), '#fff4c0', 0.04, 0.9)
    for (h, n) in levels:
        ry0 = cy + R * h
        rxx = R * math.sqrt(1 - h * h) * 0.86
        cv.shape(segs([rell(cx, ry0, rxx, rxx * 0.22, 0, 60, 0, 180)], 0.014), '#b07a44', bevel=0.005, gloss=0.4, shadow=0, outline=0.45, ow=0.005)
    draw_people(front, 1)
    return fin(cv, 'silver', 'silver')


# ============================================================== 8. The Dyson Tree Grove
def _comet_tree(cv, x, y, s, seed, windows=True):
    """A small icy comet nucleus at (x, y) with giant trees whose joined canopy is sealed in a bubble (scale s)."""
    rg = np.random.default_rng(seed)
    lt = (0.6, -0.65)
    bx, by, brx, bry = x, y - 0.36 * s, 0.40 * s, 0.39 * s
    bub = ell(bx, by, brx, bry)
    cv.add('#7ad8b0', bub * 0.06)
    cv.glow(ell(x, y - 0.40 * s, 0.30 * s, 0.22 * s), '#3a8a5a', 0.06 * s, 0.35)
    nm = rock(cv, x, y, 0.13 * s, seed, '#9a968c', light=lt, k=0.22, sx=1.6, craters=3, amb=0.12)
    cv.add('#e4f2fa', np.clip((noise(rg, 30, 2) - 0.55) * 4, 0, 1) * nm * smooth(-(XN - x) * 0.5 + (y - YN), -0.05, 0.08) * 0.5)
    # trunks rising from the ice and branches spreading into the crown
    trunks = []
    branches = []
    for (dx, tx, ty) in ((-0.07, -0.13, -0.50), (0.0, 0.0, -0.56), (0.07, 0.12, -0.50)):
        x0, y0 = x + dx * s, y - 0.07 * s
        x1, y1 = x + tx * s, y + ty * s
        w0, w1 = 0.022 * s, 0.009 * s
        trunks.append([(x0 - w0, y0), (x1 - w1, y1), (x1 + w1, y1), (x0 + w0, y0)])
        for k in range(3):
            t = 0.45 + 0.2 * k
            ax_, ay_ = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            sg = -1 if (k + int(dx * 100)) % 2 else 1
            branches.append([(ax_, ay_), (ax_ + sg * 0.10 * s, ay_ - 0.10 * s), (ax_ + sg * 0.16 * s, ay_ - 0.12 * s)])
    cv.shape(union(polys(trunks), segs(branches, 0.009 * s)), vgrad('#7a5a3a', '#3a2a1c', y - 0.6 * s, y), bevel=0.008 * s,
             gloss=0.2, shadow=0, outline=0.55, ow=0.006 * max(s, 0.5))
    if windows:
        wins = [(x + (rg.random() - 0.5) * 0.36 * s, y - (0.24 + 0.08 * rg.random()) * s, 0.008 * s, 0.006 * s) for _ in range(9)]
        wm = ells(wins, soft=0.8)
        cv.glow(wm, '#ffb050', 0.012 * s, 0.8)
        cv.add('#ffe8a8', wm)
    # the joined canopy: many leafy clusters forming a dome
    cl = []
    for i in range(46):
        a = math.pi * (1.0 + rg.random())
        rr = math.sqrt(rg.random())
        cl.append((x + math.cos(a) * rr * 0.30 * s, y - 0.40 * s + math.sin(a) * rr * 0.24 * s + 0.03 * s,
                   (0.06 + 0.04 * rg.random()) * s, (0.05 + 0.03 * rg.random()) * s))
    cl.append((x, y - 0.42 * s, 0.30 * s, 0.10 * s))
    cm = ells(cl, soft=1.0)
    leaf = full3('#2f7a3a') * (0.7 + 0.6 * noise(rg, 40 / max(s, 0.3), 2)[..., None])
    cv.shape(cm, sph(np.clip(leaf, 0, 1), x, y - 0.45 * s, 0.34 * s, lt, 0.25, 0.15, 10), bevel=0.02 * s, depth=1.2, gloss=0.2, shadow=0,
             outline=0.5, grad=0)
    lc = ells([(c[0] + 0.012 * s, c[1] - 0.015 * s, c[2] * 0.6, c[3] * 0.5) for c in cl[:-1]], soft=2.0)
    cv.add('#9ae070', lc * cm * smooth((XN - x) - (YN - y + 0.45 * s), -0.1 * s, 0.25 * s) * 0.35)
    # the bubble skin that holds the air
    rim = sub(bub, ell(bx, by, brx * 0.97, bry * 0.97, soft=3.0))
    cv.add('#a8f0d8', rim * 0.45)
    cv.add('#ffffff', segs([rell(bx, by, brx * 0.9, bry * 0.9, 0, 20, 280, 330)], 0.012 * s, soft=3.0) * 0.45)
    return bub


@reg
def hz_dyson_tree_grove():
    cv = Canvas(6108)
    space_bg(cv, '#000103', '#03060c', 90)
    sx, sy = 0.85, 0.13
    glint(cv, sx, sy, 0.07, '#fff8e0')
    cv.add('#fffef0', ell(sx, sy, 0.008, soft=1.0))
    if WIDE:
        _comet_tree(cv, -0.10, 0.80, 0.42, 82, windows=True)
        _comet_tree(cv, 1.11, 0.46, 0.30, 83, windows=True)
        _comet_tree(cv, 1.20, 0.86, 0.18, 84, windows=False)
        _comet_tree(cv, -0.18, 0.30, 0.14, 85, windows=False)
    _comet_tree(cv, 0.5, 0.84, 1.0, 81)
    return fin(cv, 'gold', 'gold')


# ============================================================== 9. The Topopolis
def _tube_pts(g, s, a0, a1, n=140):
    cx, cy, rx, ryn, ryf, wn, wf = g
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        sa, ca = math.sin(a), math.cos(a)
        ry = ryn if sa > 0 else ryf
        w = wf + (wn - wf) * ((1 + sa) / 2) ** 2
        ro = (s - 0.5) * w
        pts.append((cx + (rx + ro) * ca, cy + (ry + ro * (0.9 if sa > 0 else 0.5)) * sa))
    return pts


def _tube_band(g, s0, s1, a0, a1):
    return poly(_tube_pts(g, s1, a0, a1) + _tube_pts(g, s0, a0, a1)[::-1])


def _tube(cv, g, a0, a1, lightk=1.0):
    cx, cy, rx, ryn, ryf, wn, wf = g
    whole = _tube_band(g, 0.0, 1.0, a0, a1)
    cv.shape(whole, vgrad('#8a8070', '#2a2622', cy - ryf, cy + ryn + wn), bevel=0.004, gloss=0.3, shadow=0, outline=0.6, grad=0, ow=0.006)
    cv.over('#ffe6a0', _tube_band(g, 0.0, 0.16, a0, a1) * 0.9 * lightk)
    win1 = _tube_band(g, 0.22, 0.36, a0, a1)
    green = _tube_band(g, 0.40, 0.62, a0, a1)
    win2 = _tube_band(g, 0.66, 0.74, a0, a1)
    cv.glow(union(win1, win2), '#ffe8b0', 0.01, 0.4 * lightk)
    cv.over('#fff4d4', union(win1, win2) * 0.95)
    gt = full3('#4a8a3a') * (0.65 + 0.7 * noise(cv.rng, 70, 2)[..., None])
    cv.over(np.clip(gt, 0, 1), green * 0.95)
    # ribs across the tube
    ryy = np.where(YN > cy, ryn, ryf)
    th = np.arctan2((YN - cy) / ryy, (XN - cx) / rx)
    ribs = np.clip((np.cos(th * 160) - 0.9) / 0.1, 0, 1)
    cv.mul(ribs * whole, 0.45)
    return whole


@reg
def hz_topopolis():
    cv = Canvas(6109)
    space_bg(cv, '#000000', '#04050a', 80)
    if WIDE:
        g = (0.5, 0.40, 0.84, 0.44, 0.11, 0.30, 0.012)
        sx, sy, sr = 0.5, 0.35, 0.065
    else:
        g = (0.5, 0.47, 0.40, 0.18, 0.085, 0.085, 0.014)
        sx, sy, sr = 0.5, 0.43, 0.08
    _tube(cv, g, 180, 360, 0.6)
    K.rays(cv, sx, sy, '#fff4c0', n=12, strength=0.18, length=0.8)
    sun(cv, sx, sy, sr, '#ffffff', '#ffc848', 0.20, 1.2)
    ball(cv, sx + sr * 1.9, sy + sr * 0.2, 0.008 if WIDE else 0.011, '#2a2420', light=(-1, 0), amb=0.05, ol=0.6, spec=0.0)
    fm = _tube(cv, g, 0, 180, 1.0)
    # lights strung along the near side
    lts = [p + (0.003 if not WIDE else 0.004, 0.003 if not WIDE else 0.004) for p in _tube_pts(g, 0.82, 10, 170, 40)]
    lm = ells(lts, soft=0.8)
    cv.glow(lm, '#ffd070', 0.01, 0.7)
    cv.add('#fff4c0', lm)
    if WIDE:
        for (x, y, d) in ((0.30, 0.56, 1), (0.74, 0.50, -1), (1.08, 0.24, -1), (-0.08, 0.30, 1)):
            ball(cv, x, y, 0.006, '#d8dce4', light=(0.0, -1.0), amb=0.3, ol=0.4)
            cv.add('#9fd8ff', blur(line([(x - d * 0.008, y), (x - d * 0.05, y + 0.006)], 0.005), 0.003) * 0.7)
    # sunlight glinting on the inner rim of the near tube
    cv.add('#ffffff', _tube_band(g, 0.0, 0.08, 60, 120) * 0.5)
    return fin(cv, 'gold', 'gold')


# ============================================================== 10. Space Studies Institute (National Wonder, Earth)
@reg
def hz_space_studies_institute():
    cv = Canvas(6110)
    # warm plaster wall with dark wainscot, afternoon light falling across it
    cv.fill(vgrad('#c8a87c', '#9a7a52', 0.0, 0.6))
    cv.img = np.clip(cv.img * (0.92 + 0.14 * noise(cv.rng, 8, 3)[..., None]), 0, 1)
    shafts = polys([[(x, -0.05), (x + 0.12, -0.05), (x - 0.30, 0.62), (x - 0.42, 0.62)] for x in (0.70, 0.95, 1.20, 1.45)], soft=4.0)
    cv.add('#ffd890', shafts * 0.22)
    cv.over(vgrad('#6a4428', '#4a2e1a', 0.48, 0.60), band(0.48, 0.60))
    cv.over('#2a1a10', band(0.475, 0.485) * 0.7)
    # poster of a space colony sphere
    px0, py0, px1, py1 = 0.50, 0.06, 0.88, 0.44
    cv.shape(rect(px0, py0, px1, py1), '#e4d6b4', bevel=0.006, gloss=0.1, shadow=0.35, outline=0.5)
    cv.over(vgrad('#2a3a5a', '#5a4a6a', py0, py1), rect(px0 + 0.02, py0 + 0.02, px1 - 0.02, py1 - 0.02))
    pcx, pcy = 0.69, 0.25
    cv.over('#d8a860', ell(0.69, 0.25, 0.12, soft=6.0) * 0.25 * rect(px0 + 0.02, py0 + 0.02, px1 - 0.02, py1 - 0.02))
    ball(cv, pcx, pcy, 0.10, '#e8dcc0', light=(-0.6, -0.5), amb=0.25, ol=0.4, spec=0.2)
    cv.over('#7aa860', band(pcy - 0.016, pcy + 0.016) * ell(pcx, pcy, 0.097) * 0.9)
    cv.over('#e8a050', ell(0.56, 0.40, 0.08, 0.05) * rect(px0 + 0.02, py0 + 0.02, px1 - 0.02, py1 - 0.02) * 0.8)
    for (x, y) in ((0.55, 0.10), (0.80, 0.12), (0.84, 0.30), (0.58, 0.20)):
        cv.add('#fff4d8', ell(x, y, 0.004, soft=1.0) * 0.8)
    cv.mul(rect(px0, py0, px1, py1) * noise(cv.rng, 20, 2) * 0.25, 1.0)
    if WIDE:
        # chalkboard with diagrams, tall window with afternoon sun
        cv.shape(rect(-0.24, 0.06, 0.06, 0.40), '#6a4a2c', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.5)
        cv.over('#2c4a3a', rect(-0.225, 0.075, 0.045, 0.385))
        chalk = union(segs([rell(-0.13, 0.22, 0.06, 0.06, 0, 40)], 0.004), segs([rell(-0.13, 0.22, 0.06, 0.015, 0, 40)], 0.003),
                      segs([[(-0.20, 0.34), (-0.03, 0.12)], [(-0.03, 0.12), (0.03, 0.12)], [(-0.03, 0.12), (-0.02, 0.18)]], 0.004),
                      segs([[(x, 0.32), (x, 0.36)] for x in np.linspace(-0.19, 0.02, 9)], 0.003))
        cv.over('#e8ece4', chalk * 0.75)
        cv.shape(rect(1.02, 0.02, 1.22, 0.58), '#5a3a22', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5)
        cv.over(vgrad('#fff4d0', '#ffd890', 0.04, 0.56), rect(1.04, 0.04, 1.20, 0.56))
        cv.over('#5a3a22', union(rect(1.115, 0.04, 1.125, 0.56), rect(1.04, 0.29, 1.20, 0.30), rect(1.04, 0.16, 1.20, 0.17), rect(1.04, 0.42, 1.20, 0.43)))
        cv.over('#6a8a5a', rect(1.04, 0.44, 1.20, 0.56) * 0.35)
        # students in 1970s clothes watching from behind the bench
        studs = [(-0.13, 0.86, 0.52, '#a8682c', '#3a2414'), (-0.01, 0.88, 0.46, '#d8a83a', '#2a1a10'), (1.02, 0.88, 0.48, '#6a7a3a', '#4a2a14'),
                 (1.16, 0.86, 0.54, '#c85a2a', '#1a1008'), (0.30, 0.80, 0.34, '#7a5a8a', '#3a2414')]
        for (x, b, s, shirt, hair) in studs:
            i = [q_[0] for q_ in studs].index(x)
            skin = ('#e2b48e', '#c98f66', '#e6bd98', '#8d5c3e', '#d9a57c')[i]
            look = 1 if x < 0.45 else -1
            KP.bust(cv, x, b - s * 0.650, s * 0.54, s * 0.235, x + look * s * 0.012, b - s * 0.845, s * 0.108, shirt, skin, hair, kind=('hair', 'long', 'long', 'hair', 'hair')[i], front=True,
                    sh=0.3, d=look, mood=1 if i in (1, 3) else 0)
            if i == 0:                                                                         # a moustache, a pair of glasses, a headband: the seventies
                cv.over(hair, KP.curve_m([(x - s * 0.040, b - s * 0.792), (x + s * 0.012, b - s * 0.812), (x + s * 0.064, b - s * 0.792), (x + s * 0.012, b - s * 0.798)], 4) * 0.9)
            if i in (2, 4):
                ex, ey = x + look * s * 0.030, b - s * 0.842
                cv.over('#3a2a20', union(ring(ex - s * 0.036, ey, s * 0.030, s * 0.030, s * 0.009), ring(ex + s * 0.036, ey, s * 0.030, s * 0.030, s * 0.009)) * 0.85)
            if i == 1:
                cv.over('#c8402a', KP.tube([(x - s * 0.100, b - s * 0.900), (x + s * 0.01, b - s * 0.922), (x + s * 0.104, b - s * 0.900)], [s * 0.022] * 3) * 0.95)
    # the long workbench
    top = poly([(XMIN - 0.1, 0.60), (XMAX + 0.1, 0.60), (XMAX + 0.1, 0.80), (XMIN - 0.1, 0.80)])
    cv.shape(top, vgrad('#b8844a', '#8a5a30', 0.6, 0.8), bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5, grad=0)
    cv.mul(top * np.clip((noise(cv.rng, 3, 1) - 0.3), 0, 1) * 0 + top * (np.sin(XN * 90 + YN * 20) > 0.92) * 0.12, 1.0)
    cv.add('#ffe0a0', top * shafts * 0.2)
    cv.shape(band(0.80, 1.05), vgrad('#5a3820', '#2a1a10', 0.8, 1.0), bevel=0.008, gloss=0.2, shadow=0, outline=0.5)
    cv.over('#2a1a10', band(0.86, 0.865) * 0.6)
    # mass-driver model: rails, copper coil rings, flying bucket
    A, B = (0.07, 0.76), (0.80, 0.56)

    def P(t, off=0.0):
        return (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t + off)
    cv.mul(blur(line([P(0, 0.025), P(1, 0.012)], 0.03), 0.01), 0.35)
    for t in (0.12, 0.5, 0.88):
        x, y = P(t)
        k = 1.0 - 0.45 * t
        cv.shape(rect(x - 0.008 * k, y, x + 0.008 * k, y + 0.045 * k), '#4a3a2a', bevel=0.003, gloss=0.2, shadow=0.25, outline=0.5, ow=0.004)
    cv.shape(union(line([P(0, 0.010), P(1, 0.004)], 0.011), line([P(0, -0.012), P(1, -0.006)], 0.008)), '#c8ccd0', bevel=0.004, gloss=0.7, shadow=0.2, outline=0.55)
    cv.shape(poly([P(0.02, 0.016), P(0.06, 0.016), P(0.06, 0.05), P(0.02, 0.05)]), '#4a3a2a', bevel=0.004, shadow=0.2, outline=0.5)
    n = 9
    for i in range(n):
        t = 0.06 + 0.86 * i / (n - 1)
        x, y = P(t)
        k = 1.0 - 0.45 * t
        rm = ring(x, y - 0.002, 0.026 * k, 0.080 * k, 0.020 * k)
        cv.shape(rm, agrad('#ffc898', '#8a4a20', 40), bevel=0.006 * k + 0.002, gloss=0.7, shadow=0.25, outline=0.55, ow=0.005)
    cv.over('#2a3036', segs([[P(0.06 + 0.86 * i / (n - 1), 0.05 * (1 - 0.45 * (0.06 + 0.86 * i / (n - 1)))), P(0.04, 0.035)] for i in range(0, n, 2)], 0.003) * 0.7)
    # the bucket leaving the end of the track in a blur
    bx, by = 0.88, 0.50
    streak = poly([(bx - 0.20, by + 0.065), (bx - 0.02, by - 0.012), (bx - 0.01, by + 0.018)], soft=3.0)
    cv.add('#fff0c8', blur(streak, 0.01) * 0.55)
    cv.shape(poly([(bx - 0.03, by - 0.025), (bx + 0.03, by - 0.03), (bx + 0.022, by + 0.022), (bx - 0.022, by + 0.026)]), '#d0d4d8',
             bevel=0.008, gloss=0.7, shadow=0.2, outline=0.6)
    cv.shape(ell(bx, by - 0.027, 0.03, 0.009), '#5a6068', bevel=0.003, gloss=0.3, shadow=0, outline=0.4, ow=0.004)
    return fin(cv, 'silver', 'silver')
