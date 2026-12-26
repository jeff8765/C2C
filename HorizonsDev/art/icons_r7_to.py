"""Horizons round 7 "Tapestry", batch TO - the thread "the Orbit": living off the Earth.

Lunar and orbital industry, tethers, spin habitats, comet harvesting.
  5 technology emblems  fin(cv, 'azure')            (one object, large, on a calm space backdrop)
  7 buildings           fin(cv, 'steel') in orbit / on Luna, fin(cv, 'copper') on Mars
  3 World Wonders       fin(cv, 'gold', 'gold')     icon + splash from ONE scene function
  1 National Wonder     fin(cv, 'silver', 'silver') icon + splash
All of it is space except the Lunar and Planetary Institute (Houston): black skies, hard one-sided light.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import fig, glowdot, blade, person, ells, rects
from icons_r2_fw_a import lines as flines, polys as fpolys, bez as qbez
from icons_r3_oh import wheel, sph, ball, glint, flare, shrink, lumpy
from icons_r3_oh import bez as cbez
from icons_r6_outbound import starfield, orb, rock_field, lump, sunstar, rotf, mw

ICON = (MODE == 'icon')


# ============================================================== helpers
def lp(P, pts, soft=0.6):
    """Polygon from local (u, v) points of the frame P."""
    return poly([P(u, v) for (u, v) in pts], soft)


def stadium(P, u0, u1, r, n=12):
    """Outline of a capsule (rounded both ends) along u from u0 to u1, half-width r."""
    pts = []
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n
        pts.append(P(u1 - r + r * math.cos(a), r * math.sin(a)))
    for i in range(n + 1):
        a = math.pi / 2 + math.pi * i / n
        pts.append(P(u0 + r + r * math.cos(a), r * math.sin(a)))
    return pts


def E_pt(cx, cy, rx, ry, a, tilt=0.0):
    """Point at angle a (deg, clockwise on screen) of an ellipse rotated by tilt (deg CCW)."""
    t = math.radians(tilt)
    x, y = rx * math.cos(math.radians(a)), ry * math.sin(math.radians(a))
    return (cx + x * math.cos(t) + y * math.sin(t), cy - x * math.sin(t) + y * math.cos(t))


def arrow_arc(cx, cy, rx, ry, a0, a1, w, tilt=0.0, head=2.8):
    """Curved arrow along an ellipse from angle a0 to a1 (deg, clockwise on screen); the head is at a1."""
    n = max(10, int(abs(a1 - a0) / 2))
    pts = [E_pt(cx, cy, rx, ry, a0 + (a1 - a0) * i / n, tilt) for i in range(n + 1)]
    tip = pts[-1]
    p2 = E_pt(cx, cy, rx, ry, a1 - (a1 - a0) * 0.03, tilt)
    dx, dy = tip[0] - p2[0], tip[1] - p2[1]
    L = math.hypot(dx, dy) or 1.0
    dx, dy = dx / L, dy / L
    hl = w * head * 0.95
    shaft = [p for p in pts if math.hypot(p[0] - tip[0], p[1] - tip[1]) > hl * 0.7]
    bx, by = tip[0] - dx * hl, tip[1] - dy * hl
    hw = w * head / 2
    hm = poly([(tip[0] + dx * w * 0.2, tip[1] + dy * w * 0.2), (bx - dy * hw, by + dx * hw), (bx + dy * hw, by - dx * hw)])
    return union(line(shaft, w), hm)


def truss(p0, p1, w, n=None, lw=None):
    """Mask of a girder from p0 to p1: two rails w apart with zigzag bracing."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1e-3
    nx, ny = -dy / L, dx / L
    h = w / 2
    lw = lw or max(w * 0.17, mw(0.009, 0.0026))
    n = n or max(2, int(round(L / (w * 1.1))))
    A = [(p0[0] + nx * h, p0[1] + ny * h), (p1[0] + nx * h, p1[1] + ny * h)]
    B = [(p0[0] - nx * h, p0[1] - ny * h), (p1[0] - nx * h, p1[1] - ny * h)]
    zz = []
    for i in range(n + 1):
        t = i / float(n)
        s = h if i % 2 == 0 else -h
        zz.append((p0[0] + dx * t + nx * s, p0[1] + dy * t + ny * s))
    return union(flines([A, B], lw), flines([zz], lw * 0.75))


def cylv(col, x0, x1, hl=0.30, amb=0.32, spec=0.35):
    """Colour field of an upright cylinder spanning x0..x1, lit from the left."""
    t = np.clip((XN - x0) / max(1e-4, x1 - x0), 0, 1)
    nx = t * 2 - 1
    nz = np.sqrt(np.clip(1 - nx * nx, 0, 1))
    lam = np.clip(-0.6 * nx + 0.8 * nz, 0, 1)
    hi = np.clip(1 - np.abs(t - hl) / 0.09, 0, 1) ** 2
    return np.clip(C(col) * (amb + (1 - amb) * lam)[..., None] + spec * hi[..., None], 0, 1)


def cylh(col, y0, y1, hl=0.28, amb=0.30, spec=0.35):
    """Colour field of a lying cylinder spanning y0..y1, lit from above."""
    t = np.clip((YN - y0) / max(1e-4, y1 - y0), 0, 1)
    ny = t * 2 - 1
    nz = np.sqrt(np.clip(1 - ny * ny, 0, 1))
    lam = np.clip(-0.65 * ny + 0.76 * nz, 0, 1)
    hi = np.clip(1 - np.abs(t - hl) / 0.1, 0, 1) ** 2
    return np.clip(C(col) * (amb + (1 - amb) * lam)[..., None] + spec * hi[..., None], 0, 1)


def earth_field(cv, r, ocean='#2458b8', land='#6a8a48', desert='#b8a070', cloud=0.85):
    rng = cv.rng
    ef = full3(ocean)
    lm = np.clip((noise(rng, 1.4 / r, 4) - 0.55) * 7, 0, 1)
    dn = noise(rng, 2.5 / r, 2)
    lc = C(land) * (1 - dn[..., None] * 0.6) + C(desert) * (dn[..., None] * 0.6)
    ef = ef * (1 - lm[..., None]) + lc * lm[..., None]
    cm = np.clip((noise(rng, 2.8 / r, 4) - 0.52) * 3.2, 0, 1) * cloud
    return ef * (1 - cm[..., None]) + C('#f4f8ff') * cm[..., None]


def earth(cv, cx, cy, r, light=(-0.6, -0.5, 0.45), amb=0.03, **kw):
    return orb(cv, cx, cy, r, earth_field(cv, r, **kw), light=light, amb=amb, gamma=0.8, atmo='#8fc8ff', atmo_s=0.8)


def moon_ball(cv, cx, cy, r, light=(-0.6, -0.6, 0.5), amb=0.04, col='#b4b2ac', mare=0.35, ncr=7):
    mf = rock_field(cv, cx, cy, r, col, mare=mare, ncr=ncr)
    return orb(cv, cx, cy, r, mf, light=light, amb=amb, gamma=0.8)


def lunar_ground(cv, hz, near='#9e9c96', far='#66655f', ncr=5, warm=None, rim=0.25):
    """Grey regolith plain from the horizon hz down, with perspective-flattened craters."""
    rng = cv.rng
    g = vgrad(far, near, hz, 1.0)
    n = noise(rng, 16, 4)
    g = g * (0.86 + 0.28 * n[..., None])
    if warm is not None:
        g = g * C(warm)
    cv.over(np.clip(g, 0, 1), band(hz, 1.2, 1.0))
    for _ in range(int(ncr * (XMAX - XMIN))):
        x = randx(rng)
        t = rng.random()
        y = hz + 0.03 + t ** 1.3 * (0.97 - hz)
        d = (y - hz) / (1 - hz)
        rx = (0.02 + 0.05 * rng.random()) * (0.35 + 1.2 * d)
        ry = rx * (0.16 + 0.22 * d)
        cm = ell(x, y, rx, ry, soft=1.2)
        cv.mul(cm * np.clip((x - XN) / rx * 0.5 + 0.7, 0.2, 1), 0.4)
        cv.add('#ffffff', np.clip(shift(cm, rx * 0.12, ry * 0.35) - cm, 0, 1) * 0.28)
    cv.add('#d8d4cc', np.clip(1 - np.abs(YN - hz) / 0.01, 0, 1) * rim)


def glass_dome(cv, cx, base, rx, ry, lit='#ffd890', tint='#7fb0d8', ribs=2, sun=-1, shadow=0.0, inner=True):
    """A glass dome with a lit town inside; sun = -1 light from the left."""
    rng = cv.rng
    dm = ell(cx, base, rx, ry) * (YN <= base)
    if shadow:
        sh = ell(cx - sun * (rx + shadow * 0.5), base + ry * 0.04, rx + shadow * 0.5, ry * 0.16, soft=2.0)
        cv.mul(sh, 0.55)
    cv.shape(dm, vgrad(mix(tint, '#0c1420', 0.62), mix(tint, '#1a222c', 0.72), base - ry, base), bevel=0, gloss=0,
             shadow=0.2, outline=0.6, grad=0, ow=mw(0.012, 0.004))
    if inner:
        bl, wl = [], []
        nb = int(5 + rx * 40)
        for i in range(nb):
            x = cx + (rng.random() * 2 - 1) * rx * 0.78
            hmax = ry * math.sqrt(max(0.0, 1 - ((x - cx) / rx) ** 2))
            h = hmax * (0.25 + 0.5 * rng.random())
            w = rx * (0.05 + 0.07 * rng.random())
            bl.append((x - w, base - h, x + w, base))
            for k in range(2):
                wy = base - h * (0.3 + 0.45 * k)
                wl.append((x - w * 0.5, wy - ry * 0.025, x + w * 0.5, wy + ry * 0.015))
        bm = rects(bl)
        wm = rects(wl)
        cv.over('#4a4038', bm * dm * 0.9)
        cv.add(lit, wm * bm * dm * 0.95)
        cv.glow(bm * dm, lit, rx * 0.15, 0.25)
    # glass: highlight on the sunward shoulder, ribs, rim
    hl = rot(ell(cx + sun * rx * 0.42, base - ry * 0.62, rx * 0.30, ry * 0.16, soft=3.0), sun * 35, cx + sun * rx * 0.42, base - ry * 0.62)
    cv.add('#ffffff', hl * dm * 0.55)
    rib = Z()
    w = mw(0.007, 0.0022)
    for f in [0.33, 0.66][:ribs]:
        rib = union(rib, np.clip(ell(cx, base, rx * f + w, ry + w) - ell(cx, base, max(0.001, rx * f - w), ry - w), 0, 1))
    rib = union(rib, np.clip(ell(cx, base, rx, ry * 0.55 + w) - ell(cx, base, rx, ry * 0.55 - w), 0, 1) * (YN < base - ry * 0.3))
    cv.over('#c8d4de', rib * dm * 0.35)
    cv.over('#d8dee6', np.clip(dm - shrink(dm, mw(0.012, 0.004)), 0, 1) * 0.6)
    cv.shape(rect(cx - rx * 1.02, base - mw(0.018, 0.006), cx + rx * 1.02, base + mw(0.006, 0.002)), '#a8acb2', bevel=0.004,
             gloss=0.3, shadow=0, outline=0.4, ow=mw(0.008, 0.003))
    return dm


def spire(cv, cx, base, h, w, col='#dfe3e8', lit='#ffd890', beacon='#ff5a40', sun=-1):
    top = base - h
    m = poly([(cx - w * 0.5, base), (cx - w * 0.16, top + h * 0.16), (cx, top), (cx + w * 0.16, top + h * 0.16), (cx + w * 0.5, base)])
    g = hgrad(lighten(col, 0.25), darken(col, 0.5), cx - w * 0.5, cx + w * 0.5) if sun < 0 else \
        hgrad(darken(col, 0.5), lighten(col, 0.25), cx - w * 0.5, cx + w * 0.5)
    cv.shape(m, g, bevel=0, gloss=0, shadow=0.3, outline=0.6, grad=0, ow=mw(0.012, 0.004))
    sl = Z()
    for k in range(6):
        y = base - h * (0.12 + 0.11 * k)
        ww = w * (0.5 - 0.34 * (base - y) / h) * 0.5
        sl = union(sl, rect(cx - ww, y - h * 0.012, cx + ww, y + h * 0.006))
    cv.add(lit, sl * m * 0.85)
    by = top + h * 0.24
    bulb = ell(cx, by, w * 0.62, w * 0.30)
    cv.shape(bulb, col, bevel=w * 0.2, gloss=0.6, shadow=0.2, outline=0.6, ow=mw(0.01, 0.004))
    cv.add(lit, rect(cx - w * 0.62, by - w * 0.06, cx + w * 0.62, by + w * 0.05) * bulb * 0.95)
    cv.glow(rect(cx - w * 0.62, by - w * 0.06, cx + w * 0.62, by + w * 0.05) * bulb, lit, w * 0.3, 0.5)
    glowdot(cv, cx, top + mw(0.006, 0.002), mw(0.012, 0.004), beacon, g=3.0)
    return m


def suit(cv, x, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, col='#eceef0', visor='#d0a038', sh=0.0, rim=None):
    """A person in a pressure suit with a backpack and a gold visor."""
    m, hand, (hx, hy), hr = fig(x, base, s, d, arm, arm2, stride, lean)
    px0, px1 = sorted([x - d * s * 0.21, x - d * s * 0.05])
    pack = rrect(px0, base - s * 0.80, px1, base - s * 0.48, s * 0.02)
    ow = mw(0.008, 0.003)
    cv.shape(pack, darken(col, 0.18), bevel=s * 0.03, gloss=0.4, shadow=sh, outline=0.55, ow=ow)
    cv.shape(m, col, bevel=s * 0.04, gloss=0.35, shadow=sh, outline=0.55, ow=ow)
    helm = ell(hx, hy, hr * 1.35)
    cv.shape(helm, lighten(col, 0.1), bevel=s * 0.03, gloss=0.6, shadow=0, outline=0.55, ow=ow)
    cv.shape(ell(hx + d * hr * 0.45, hy + hr * 0.1, hr * 0.8, hr * 0.85) * helm, visor, bevel=s * 0.02, gloss=0.8, shadow=0,
             outline=0.4, ow=ow)
    if rim:
        allm = union(m, helm, pack)
        cv.add(rim, np.clip(allm - shift(allm, s * 0.04, 0.0), 0, 1) * 0.7)
    return m


def capsule(cv, x, y, s, ang=90, col='#eef0f2', win='#24406e', sh=0.3):
    """Gumdrop crew capsule; the nose points to screen angle ang (deg CCW); s = its height."""
    P = rotf(x, y, ang)
    ow = mw(0.008, 0.003)
    shield = lp(P, [(-0.26 * s, -0.46 * s), (-0.37 * s, -0.30 * s), (-0.41 * s, 0.0), (-0.37 * s, 0.30 * s), (-0.26 * s, 0.46 * s)])
    cv.shape(shield, '#6a5240', bevel=mw(0.01, s * 0.05), gloss=0.3, shadow=sh, outline=0.6, ow=ow)
    body = lp(P, [(-0.30 * s, -0.44 * s), (0.22 * s, -0.17 * s), (0.30 * s, -0.13 * s), (0.30 * s, 0.13 * s), (0.22 * s, 0.17 * s),
                  (-0.30 * s, 0.44 * s)])
    cv.shape(body, col, bevel=mw(0.02, s * 0.1), gloss=0.5, shadow=sh, outline=0.6, ow=ow)
    w = lp(P, [(-0.04 * s, -0.22 * s), (0.10 * s, -0.15 * s), (0.10 * s, -0.04 * s), (-0.04 * s, -0.07 * s)])
    cv.shape(w, win, bevel=0.004, gloss=0.8, shadow=0, outline=0.4, ow=ow)
    cv.shape(lp(P, [(0.29 * s, -0.08 * s), (0.36 * s, -0.08 * s), (0.36 * s, 0.08 * s), (0.29 * s, 0.08 * s)]), '#70767e',
             bevel=0.004, gloss=0.4, shadow=0, outline=0.5, ow=ow)
    return body


def tug(cv, x, y, s, ang=0, col='#d8dce2', stripe='#e0a030', plume='#8fd0ff', pk=0.8, lights='#ffb040'):
    """Small boxy space tug; u forward = screen angle ang; s = length."""
    P = rotf(x, y, ang)
    ow = mw(0.008, 0.003)
    noz = lp(P, [(-0.64 * s, -0.14 * s), (-0.48 * s, -0.09 * s), (-0.48 * s, 0.09 * s), (-0.64 * s, 0.14 * s)])
    if plume:
        bx, by = P(-0.66 * s, 0)
        flare(cv, bx, by, 180 - ang, s * 0.9, s * 0.10, plume, strength=pk)
    cv.shape(noz, '#6a6e76', bevel=0.004, gloss=0.4, shadow=0, outline=0.6, ow=ow)
    body = lp(P, [(-0.5 * s, -0.24 * s), (0.32 * s, -0.24 * s), (0.5 * s, -0.09 * s), (0.5 * s, 0.09 * s), (0.32 * s, 0.24 * s),
                  (-0.5 * s, 0.24 * s)])
    cv.shape(body, col, bevel=mw(0.015, s * 0.08), gloss=0.5, shadow=0, outline=0.6, ow=ow)
    cv.over(stripe, lp(P, [(-0.24 * s, -0.3 * s), (-0.08 * s, -0.3 * s), (-0.08 * s, 0.3 * s), (-0.24 * s, 0.3 * s)]) * body * 0.9)
    cv.shape(lp(P, [(0.28 * s, -0.14 * s), (0.42 * s, -0.07 * s), (0.42 * s, 0.02 * s), (0.28 * s, 0.02 * s)]), '#203a60',
             bevel=0.003, gloss=0.8, shadow=0, outline=0.3, ow=ow)
    if lights:
        for v in (-0.24, 0.24):
            glowdot(cv, *P(0.1 * s, v * s), max(mw(0.008, 0.0025), s * 0.03), lights, g=2.5, strength=0.7)
    return body


def ice_block(cv, x, y, s, ang=0, glowk=0.35):
    """A clean-cut block of comet ice (cube, three faces)."""
    P = rotf(x, y, ang)
    top = lp(P, [(0, -0.5 * s), (0.5 * s, -0.26 * s), (0, -0.02 * s), (-0.5 * s, -0.26 * s)])
    lft = lp(P, [(-0.5 * s, -0.26 * s), (0, -0.02 * s), (0, 0.52 * s), (-0.5 * s, 0.28 * s)])
    rgt = lp(P, [(0, -0.02 * s), (0.5 * s, -0.26 * s), (0.5 * s, 0.28 * s), (0, 0.52 * s)])
    allm = union(top, lft, rgt)
    if glowk:
        cv.glow(allm, '#8fd8ff', s * 0.5, glowk)
    cv.shape(allm, '#cfefff', bevel=0, gloss=0, shadow=0, outline=0.6, ow=mw(0.008, 0.003))
    cv.over('#f6fdff', top * 0.95)
    cv.over('#a8dcf6', lft * 0.95)
    cv.over('#5aa4d4', rgt * 0.95)
    n = noise(cv.rng, 40 / max(s, 0.05) * 0.05, 2)
    cv.over('#ffffff', allm * np.clip((n - 0.6) * 3, 0, 1) * 0.35)
    edge = flines([[P(-0.5 * s, -0.26 * s), P(0, -0.02 * s), P(0.5 * s, -0.26 * s)], [P(0, -0.02 * s), P(0, 0.52 * s)]],
                  mw(0.008, max(0.002, s * 0.03)))
    cv.add('#ffffff', edge * allm * 0.6)
    return allm


def snowflake(cx, cy, r, w):
    segs = []
    for i in range(6):
        a = math.radians(90 + 60 * i)
        ca, sa = math.cos(a), -math.sin(a)
        segs.append(((cx, cy), (cx + ca * r, cy + sa * r)))
        for f, L in ((0.52, 0.36), (0.78, 0.22)):
            bx, by = cx + ca * r * f, cy + sa * r * f
            for da in (-55, 55):
                b = a + math.radians(da)
                segs.append(((bx, by), (bx + math.cos(b) * r * L, by - math.sin(b) * r * L)))
    return flines(segs, w)


def bolt_m(cx, cy, h):
    pts = [(0.08, -0.5), (-0.24, 0.06), (-0.02, 0.06), (-0.14, 0.5), (0.24, -0.1), (0.02, -0.1), (0.18, -0.5)]
    return poly([(cx + u * h, cy + v * h) for (u, v) in pts])


def drop_m(cx, cy, r):
    return union(ell(cx, cy, r), poly([(cx - r * 0.93, cy - r * 0.35), (cx, cy - r * 2.5), (cx + r * 0.93, cy - r * 0.35)]))


def mesh(scale, w=0.14, ang=0.0):
    """Diamond net texture (1 on the strands), `scale` cells per unit."""
    a = math.radians(ang)
    u = (XN * math.cos(a) - YN * math.sin(a)) * scale
    v = (XN * math.sin(a) + YN * math.cos(a)) * scale
    d1 = 0.5 - np.abs(((u + v) % 1.0) - 0.5)
    d2 = 0.5 - np.abs(((u - v) % 1.0) - 0.5)
    m1 = np.clip((w - d1) / w * 3, 0, 1)
    m2 = np.clip((w - d2) / w * 3, 0, 1)
    return np.maximum(m1, m2).astype(np.float32)


def crawler(cv, x, base, s, d=1, body='#b2b4b8', can='#f2c040', canglow=0.8, shadow=True, sun=-1, scoop=True):
    """Boxy tracked regolith crawler with a glowing helium canister on its back. s = length; d = facing."""
    def X_(u):
        return x + d * u * s

    def Y_(v):
        return base + v * s

    def LP(pts):
        return poly([(X_(u), Y_(v)) for (u, v) in pts])

    def LR(u0, v0, u1, v1, r=0.0):
        xa, xb = sorted([X_(u0), X_(u1)])
        return rrect(xa, Y_(v0), xb, Y_(v1), r * s) if r else rect(xa, Y_(v0), xb, Y_(v1))
    ow = mw(0.01, max(0.0025, s * 0.012))
    if shadow:
        sm = poly([(X_(-0.52), base), (X_(0.52), base), (X_(0.52) - sun * s * 0.55, base + s * 0.05), (X_(-0.52) - sun * s * 0.55, base + s * 0.05)], soft=2.0)
        cv.mul(blur(sm, s * 0.01), 0.7)
    tr = LR(-0.52, -0.19, 0.52, 0.0, 0.09)
    cv.shape(tr, '#2c2c30', bevel=s * 0.04, gloss=0.2, shadow=0, outline=0.65, ow=ow)
    if not ICON:
        tm = Z()
        for i in range(26):
            u = -0.48 + i * 0.96 / 25
            tm = union(tm, LR(u - 0.008, -0.19, u + 0.008, -0.165))
            tm = union(tm, LR(u - 0.008, -0.025, u + 0.008, 0.0))
        cv.over('#55565c', tm * tr * 0.8)
    for i in range(4):
        u = -0.36 + i * 0.24
        cv.shape(ell(X_(u), Y_(-0.095), s * 0.062), '#6a6c72', bevel=s * 0.025, gloss=0.5, shadow=0, outline=0.5, ow=ow)
        cv.over('#3a3a40', ell(X_(u), Y_(-0.095), s * 0.022))
    if scoop:
        sc = LP([(0.46, -0.10), (0.63, -0.03), (0.66, 0.0), (0.46, 0.0)])
        cv.shape(sc, '#8a8c90', bevel=s * 0.015, gloss=0.4, shadow=0, outline=0.6, ow=ow)
        cv.shape(LP([(0.42, -0.24), (0.58, -0.08), (0.55, -0.06), (0.40, -0.20)]), '#6a6c72', bevel=0.003, gloss=0.3, shadow=0,
                 outline=0.5, ow=ow)
    hull = LP([(-0.48, -0.17), (0.47, -0.17), (0.47, -0.29), (0.37, -0.42), (-0.48, -0.42)])
    lit = lighten(body, 0.12)
    cv.shape(hull, vgrad(lit, darken(body, 0.35), Y_(-0.42), Y_(-0.17)), bevel=s * 0.03, gloss=0.35, shadow=0, outline=0.65, ow=ow)
    cv.over(darken(body, 0.35), (LR(-0.48, -0.30, 0.47, -0.285)) * hull * 0.6)
    win = LP([(0.20, -0.39), (0.34, -0.39), (0.42, -0.30), (0.20, -0.30)])
    cv.shape(win, '#1c3050', bevel=0.004, gloss=0.9, shadow=0, outline=0.4, ow=ow)
    cv.add('#7fa8d8', LP([(0.24, -0.385), (0.28, -0.385), (0.25, -0.305), (0.22, -0.305)]) * 0.5)
    # the canister on its back
    cm = LR(-0.42, -0.61, 0.14, -0.415, 0.09)
    if canglow:
        cv.glow(cm, can, s * 0.14, canglow)
    cv.shape(cm, cylh(lighten(can, 0.2), Y_(-0.61), Y_(-0.415), spec=0.5), bevel=s * 0.02, gloss=0.4, shadow=0.2, outline=0.65, ow=ow,
             grad=0)
    bands = union(LR(-0.31, -0.62, -0.27, -0.41), LR(-0.01, -0.62, 0.03, -0.41))
    cv.over('#7a6a40', bands * cm * 0.85)
    cv.add('#fff6c8', LR(-0.40, -0.585, 0.12, -0.56) * cm * 0.5)
    cv.shape(LR(-0.36, -0.44, 0.08, -0.40), '#80848a', bevel=0.003, gloss=0.3, shadow=0, outline=0.5, ow=ow)
    return hull


def comet_nucleus(cv, x, y, r, seed=5, light=(-0.8, -0.4), ang=0.0, col='#2c2c30', ice_k=0.4):
    m = lump(cv, x, y, r, col=col, light=light, seed=seed, rim=0.45, ang=ang)
    n = noise(cv.rng, 3.5 / r, 3)
    ice = np.clip((n - 0.70) * 6, 0, 1) * m
    cv.over('#cfe6f2', ice * ice_k)
    n2 = noise(cv.rng, 7.0 / r, 2)
    cv.mul(np.clip((n2 - 0.5) * 3, 0, 1) * m, 0.35)
    return m


def floodlight(cv, lx, ly, tx, ty, spread, col='#ffe0a0', k=0.22, dot=0.012):
    dx, dy = tx - lx, ty - ly
    L = math.hypot(dx, dy) or 1e-3
    nx, ny = -dy / L, dx / L
    cone = poly([(lx, ly), (tx + nx * spread, ty + ny * spread), (tx - nx * spread, ty - ny * spread)], soft=2.0)
    cv.add(col, blur(cone, spread * 0.25) * k)
    glowdot(cv, lx, ly, dot, col, g=3.0, strength=0.9)


def smile_floor(x, base, curve):
    return base - curve * (x - 0.5) ** 2


# ============================================================== TECHNOLOGY EMBLEMS (azure, no badge)
def hz_tech_in_situ_resources():
    cv = Canvas(7301)
    cv.fill(rgrad(0.5, 0.42, 0.78, '#1c2438', '#03050b'))
    starfield(cv, 22, 0.7, big=0)
    cx, cy = 0.5, 0.40
    # gas flask (a pressure bottle), from lower right to upper left
    P = rotf(cx, cy, 135)
    body = poly(stadium(P, -0.37, 0.14, 0.075))
    cv.shape(body, '#e9edf2', bevel=0.04, gloss=0.5, shadow=0.4, outline=0.7)
    cv.over('#2f8cff', lp(P, [(-0.14, -0.09), (-0.05, -0.09), (-0.05, 0.09), (-0.14, 0.09)]) * body * 0.95)
    cv.shape(lp(P, [(0.12, -0.032), (0.21, -0.032), (0.21, 0.032), (0.12, 0.032)]), '#9aa4b0', bevel=0.012, gloss=0.5, shadow=0,
             outline=0.65)
    cv.shape(lp(P, [(0.205, -0.07), (0.245, -0.07), (0.245, 0.07), (0.205, 0.07)]), '#c8d0d8', bevel=0.014, gloss=0.6,
             shadow=0.2, outline=0.65)
    # miner's pick, from lower left to upper right
    P = rotf(cx, cy, 45)
    handle = lp(P, [(-0.40, -0.027), (0.30, -0.027), (0.30, 0.027), (-0.40, 0.027)])
    cv.shape(handle, '#d8dce2', bevel=0.02, gloss=0.4, shadow=0.4, outline=0.7)
    cv.shape(lp(P, [(-0.40, -0.032), (-0.22, -0.032), (-0.22, 0.032), (-0.40, 0.032)]), '#3a4250', bevel=0.014, gloss=0.3,
             shadow=0, outline=0.6)
    head = lp(P, [(0.19, -0.27), (0.33, -0.06), (0.355, 0.0), (0.33, 0.06), (0.19, 0.27), (0.28, 0.045), (0.28, -0.045)])
    cv.shape(head, '#8c96a2', bevel=0.03, gloss=0.7, shadow=0.4, outline=0.75)
    # the grey lunar boulder in front
    m = lump(cv, 0.5, 0.60, 0.165, col='#8e8d88', light=(-0.6, -0.7), seed=11, rim=0.5)
    cr = union(ell(0.44, 0.57, 0.035, 0.022), ell(0.56, 0.65, 0.025, 0.016), ell(0.53, 0.53, 0.018, 0.012))
    cv.mul(cr * m, 0.35)
    cv.add('#ffffff', np.clip(shift(cr, 0.006, 0.008) - cr, 0, 1) * m * 0.35)
    # a bead of water at its foot and one drop falling
    cv.shape(ell(0.5, 0.762, 0.022, 0.016), '#3a9cff', bevel=0.008, gloss=0.9, shadow=0, outline=0.5)
    dm = drop_m(0.5, 0.865, 0.036)
    cv.glow(dm, '#3fa8ff', 0.035, 0.9)
    cv.shape(dm, '#2a8cff', bevel=0.025, gloss=1.0, shadow=0, outline=0.65)
    cv.add('#ffffff', ell(0.488, 0.855, 0.009, 0.014, soft=1.5) * 0.8)
    return fin(cv, 'azure')


def hz_tech_helium3_mining():
    cv = Canvas(7302)
    cv.fill(vgrad('#020206', '#0b0a10'))
    starfield(cv, 25, 0.7, big=0)
    # crescent Moon of grey dust, lit from below like a cradle
    moon_ball(cv, 0.5, 0.53, 0.33, light=(-0.3, 0.85, -0.40), amb=0.05, mare=0.25, ncr=9)
    # the glowing vial above it
    P = rotf(0.5, 0.35, 97)
    tube = poly(stadium(P, -0.22, 0.21, 0.088))
    cv.glow(tube, '#ffc840', 0.09, 0.95)
    cv.shape(tube, '#f6e2a0', bevel=0.03, gloss=0.3, shadow=0, outline=0.75)
    cv.add('#fff8d8', tube * rgrad(0.5, 0.36, 0.17, '#ffffff', '#000000')[..., 0] * 0.55)
    # two protons and a neutron circling inside
    ox, oy = P(-0.01, 0)
    orbit = rot(np.clip(ell(ox, oy, 0.062, 0.115) - ell(ox, oy, 0.055, 0.108), 0, 1), 7, ox, oy)
    cv.over('#a87a20', orbit * 0.6)
    for (a, col) in ((200, '#c86a1a'), (320, '#c86a1a'), (80, '#7a7a80')):
        px, py = E_pt(ox, oy, 0.058, 0.111, a, 7)
        cv.shape(ell(px, py, 0.034), col, bevel=0.014, gloss=0.7, shadow=0, outline=0.75, ow=0.01)
    # glass highlight and stopper
    cv.add('#ffffff', lp(P, [(-0.15, -0.066), (0.15, -0.066), (0.15, -0.045), (-0.15, -0.045)], soft=1.5) * tube * 0.55)
    cv.shape(lp(P, [(0.19, -0.075), (0.28, -0.065), (0.28, 0.065), (0.19, 0.075)]), '#55555c', bevel=0.012, gloss=0.4, shadow=0.2,
             outline=0.7)
    return fin(cv, 'azure')


def hz_tech_spin_gravity():
    cv = Canvas(7303)
    cv.fill(rgrad(0.5, 0.5, 0.78, '#14243c', '#020308'))
    starfield(cv, 25, 0.7, big=0)
    cx, cy, tl = 0.5, 0.53, -10
    rx, ry = 0.415, 0.415 * 0.42 + 0.06
    am = arrow_arc(cx, cy, rx, ry, 196, 332, 0.034, tilt=tl)
    cv.shape(am, '#4a7cc4', bevel=0.012, gloss=0.5, shadow=0, outline=0.65)
    wheel(cv, cx, cy, 0.315, k=0.42, tilt=tl, tube=0.052, col='#f4f6f8', spokes=4, hub=0.068, win='#9fd0ff', nwin=7)
    am2 = arrow_arc(cx, cy, rx, ry, 16, 152, 0.034, tilt=tl)
    cv.shape(am2, '#78aef2', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.7)
    return fin(cv, 'azure')


def hz_tech_space_tethers():
    cv = Canvas(7304)
    cv.fill(vgrad('#010309', '#0d2254', 0.0, 0.85))
    starfield(cv, 25, 0.7, big=0)
    earth(cv, 0.30, 1.76, 1.05, light=(0.25, -0.9, 0.35), amb=0.06)
    a, b = (0.83, 0.13), (0.37, 0.53)
    cm = line([a, b], 0.024)
    cv.glow(cm, '#cfe0ff', 0.025, 0.4)
    cv.shape(cm, hgrad('#ffffff', '#9aa6b4', 0.3, 0.9), bevel=0.005, gloss=0.6, shadow=0, outline=0.6, ow=0.009)
    # the head end: a small counterweight station
    cv.shape(union(rect(0.66, 0.11, 0.78, 0.15), rect(0.88, 0.11, 0.93, 0.15)), '#2a4a9a', bevel=0.004, gloss=0.6, shadow=0,
             outline=0.6)
    cv.over('#6a8ad0', rects([(x, 0.11, x + 0.006, 0.15) for x in (0.70, 0.74)]) * 0.6)
    cv.shape(rrect(0.775, 0.095, 0.885, 0.165, 0.014), '#c8d0da', bevel=0.016, gloss=0.5, shadow=0, outline=0.75)
    glowdot(cv, 0.83, 0.13, 0.01, '#ffb040', g=2.5)
    # the capsule at the tip, hanging nose-first from the cable
    ang = math.degrees(math.atan2(-(a[1] - b[1]), a[0] - b[0]))
    capsule(cv, b[0] - 0.08 * math.cos(math.radians(ang)), b[1] + 0.08 * math.sin(math.radians(ang)), 0.24, ang=ang)
    return fin(cv, 'azure')


def hz_tech_comet_harvesting():
    cv = Canvas(7305)
    cv.fill(rgrad(0.25, 0.85, 1.1, '#0e1a24', '#020306'))
    starfield(cv, 25, 0.7, big=0)
    nx_, ny_ = 0.40, 0.58
    d = np.sqrt((XN - nx_) ** 2 + (YN - ny_) ** 2)
    fade = np.clip(1 - d / 0.75, 0, 1) ** 1.2
    dust = poly([(nx_ - 0.10, ny_ - 0.10), (0.80, -0.02), (1.02, 0.24), (nx_ + 0.12, ny_ + 0.04)], soft=1.0)
    cv.add('#eef6ff', blur(dust, 0.05) * fade * 0.85)
    ion = line([(nx_, ny_), (0.98, 0.02)], 0.03, soft=1.0)
    cv.add('#8fe8ff', blur(ion, 0.012) * fade * 0.9)
    cv.glow(ell(nx_, ny_, 0.24), '#bfefff', 0.07, 0.6)
    m = comet_nucleus(cv, nx_, ny_, 0.215, seed=21, light=(-0.75, 0.45), ang=-30, col='#38383e', ice_k=0.5)
    # jets from the sunlit side
    for (jx, jy, jx2, jy2) in ((0.24, 0.66, 0.14, 0.74), (0.30, 0.76, 0.24, 0.86)):
        cv.add('#dff6ff', blur(line([(jx, jy), (jx2, jy2)], 0.012, soft=1.0), 0.008) * 0.55)
    # the harpoon line coming in from the lower right, hooked into the nucleus
    ax, ay = 0.56, 0.68
    cv.shape(line([(0.97, 0.98), (ax + 0.05, ay + 0.05)], 0.011), '#e8eef4', bevel=0.003, gloss=0.4, shadow=0, outline=0.6, ow=0.008)
    P = rotf(ax, ay, math.degrees(math.atan2(-(ay - 0.98), ax - 0.97)))
    rod = lp(P, [(-0.01, -0.016), (0.10, -0.016), (0.10, 0.016), (-0.01, 0.016)])
    barbs = union(lp(P, [(0.0, -0.012), (0.06, -0.05), (0.045, -0.012)]), lp(P, [(0.0, 0.012), (0.06, 0.05), (0.045, 0.012)]))
    cv.shape(union(rod, barbs), '#9fe0f0', bevel=0.008, gloss=0.6, shadow=0, outline=0.7)
    cv.mul(blur(ell(ax - 0.005, ay - 0.003, 0.03, 0.02), 0.006) * m, 0.4)
    return fin(cv, 'azure')


# ============================================================== BUILDINGS
def hz_sabatier_propellant_plant():
    cv = Canvas(7306)
    hz = 0.60
    cv.fill(vgrad('#8a5a3c', '#e8b47e', 0.0, hz))
    cv.shape(poly([(XMIN, hz + 0.01), (0.62, hz + 0.01), (0.70, hz - 0.05), (0.86, hz - 0.055), (0.92, hz - 0.02), (XMAX, hz - 0.02),
                   (XMAX, hz + 0.02)]), '#b07050', bevel=0, gloss=0, shadow=0, outline=0, grad=0)
    K.land(cv, '#b5532c', hz, haze_col='#e8a878', haze=0.45, rough=0.35)
    for (x, y, r) in ((0.12, 0.88, 0.03), (0.86, 0.90, 0.025), (0.30, 0.80, 0.015), (0.70, 0.83, 0.014)):
        cv.shape(ell(x, y, r, r * 0.6), '#6a2e18', bevel=0.01, gloss=0.2, shadow=0.4, outline=0.5)
    cx, top, bot, hw, ry = 0.50, 0.40, 0.76, 0.205, 0.055
    cv.mul(blur(ell(cx + 0.08, bot + 0.02, hw * 1.25, 0.05), 0.01), 0.5)
    # oxygen pipe and tank (blue, left), methane pipe and tank (orange, right)
    cv.shape(flines([[(cx - hw + 0.03, 0.56), (0.20, 0.56), (0.20, 0.70)]], 0.042), '#2f7fe0', bevel=0.016, gloss=0.6, shadow=0.35,
             outline=0.65)
    cv.shape(flines([[(cx + hw - 0.03, 0.50), (0.80, 0.50), (0.80, 0.68)]], 0.042), '#f08a20', bevel=0.016, gloss=0.6,
             shadow=0.35, outline=0.65)
    ball(cv, 0.17, 0.76, 0.075, '#3a8af0', ol=0.65, sh=0.4)
    ball(cv, 0.83, 0.76, 0.08, '#f59a30', ol=0.65, sh=0.4)
    # the reactor drum
    body = union(rect(cx - hw, top, cx + hw, bot), ell(cx, bot, hw, ry))
    cv.shape(body, cylv('#b8c0c8', cx - hw, cx + hw), bevel=0.012, gloss=0.2, shadow=0.3, outline=0.7, grad=0)
    for y in (0.50, 0.66):
        bandm = np.clip(ell(cx, y + 0.012, hw, ry) - ell(cx, y - 0.012, hw, ry), 0, 1) * body
        cv.over('#4a525c', bandm * 0.6)
    cv.shape(ell(cx, top, hw, ry), vgrad('#e4e8ec', '#a8b0b8', top - ry, top + ry), bevel=0.012, gloss=0.4, shadow=0, outline=0.6)
    cv.shape(rrect(cx - 0.05, 0.56, cx + 0.05, 0.64, 0.012), '#3a4048', bevel=0.008, depth=-1, gloss=0.3, shadow=0, outline=0.5)
    glowdot(cv, cx, 0.60, 0.012, '#ffb040', g=2.5)
    # vent stack and its thin plume
    cv.shape(rect(cx + 0.06, top - 0.16, cx + 0.10, top - 0.01), cylv('#c8d0d8', cx + 0.06, cx + 0.10), bevel=0.006, gloss=0.3,
             shadow=0.2, outline=0.65, grad=0)
    pm = Z()
    for i in range(6):
        pm = union(pm, ell(cx + 0.08 + i * 0.045, top - 0.19 - i * 0.03, 0.018 + i * 0.008, 0.014 + i * 0.006, soft=3.0))
    cv.over('#f6f2ea', pm * 0.6)
    return fin(cv, 'copper')


def hz_asteroid_bakeout_kilns():
    cv = Canvas(7307)
    K.interior(cv, '#0c0e14', '#2c3240', cx=0.42, cy=0.5)
    # duct from the kiln to the cold plate
    cv.shape(flines([qbez((0.46, 0.21), (0.62, 0.05), (0.78, 0.22))], 0.05), '#6a727e', bevel=0.018, gloss=0.5, shadow=0.3,
             outline=0.65)
    # the kiln
    kb = rrect(0.10, 0.20, 0.63, 0.88, 0.03)
    cv.shape(kb, vgrad('#7e8692', '#3a404a', 0.2, 0.88), bevel=0.03, gloss=0.3, shadow=0.45, outline=0.75)
    for (x, y) in ((0.14, 0.24), (0.59, 0.24), (0.14, 0.84), (0.59, 0.84)):
        cv.shape(ell(x, y, 0.012), '#9aa2ac', bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    op = rrect(0.165, 0.33, 0.565, 0.80, 0.05)
    cv.glow(op, '#ff7a18', 0.06, 0.7)
    cv.shape(rrect(0.15, 0.315, 0.58, 0.815, 0.06), '#e07a30', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
    cv.over(rgrad(0.365, 0.58, 0.34, '#ffe08a', '#b43c0a'), op)
    # the split boulder, its cut faces glowing
    whole = lumpy(0.365, 0.625, 0.135, 31, k=0.14)
    for (side, dx) in ((-1, -0.045), (1, 0.045)):
        half = shift(whole * ((XN - 0.365) * side > 0), dx, 0.0)
        cv.shape(half, '#1a1a1e', bevel=0.035, gloss=0.3, shadow=0.35, outline=0.75)
        cv.add('#ff9a40', np.clip(half - shift(half, 0.0, 0.014), 0, 1) * 0.5)
        fx = 0.365 + dx
        face = shift(whole, dx, 0.0) * ell(fx, 0.625, 0.03, 0.16) * ((XN - fx) * side < 0.0)
        cv.shape(face, '#ff8a28', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
        cv.over('#fff0b0', ell(fx - side * 0.018, 0.625, 0.012, 0.08, soft=2.0) * face * 0.8)
        cn = noise(cv.rng, 40, 2)
        cv.mul(face * np.clip((cn - 0.62) * 6, 0, 1), 0.5)
    cv.shape(rects([(0.19, 0.745, 0.54, 0.760)]), '#4a3a30', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    # the cold plate beside it, beaded with ice
    pl = rrect(0.67, 0.22, 0.895, 0.86, 0.02)
    cv.glow(pl, '#7fd0ff', 0.04, 0.45)
    cv.shape(pl, vgrad('#d8f0fc', '#6aa4c8', 0.22, 0.86), bevel=0.02, gloss=0.5, shadow=0.4, outline=0.75)
    fins = rects([(0.69, 0.27 + i * 0.07, 0.875, 0.282 + i * 0.07) for i in range(9)])
    cv.over('#4a7fa4', fins * pl * 0.55)
    fr = np.clip((noise(cv.rng, 30, 3) - 0.5) * 3, 0, 1)
    cv.over('#ffffff', fr * pl * 0.35)
    rng = cv.rng
    for i in range(16):
        x = 0.69 + rng.random() * 0.19
        y = 0.26 + rng.random() * 0.56
        r = 0.010 + 0.012 * rng.random()
        cv.shape(ell(x, y, r, r * 1.15), '#bfe8ff', bevel=r * 0.6, gloss=0.9, shadow=0, outline=0.45, ow=0.006)
    # vapour drifting up to the duct
    vm = union(ell(0.40, 0.30, 0.05, 0.03, soft=4.0), ell(0.45, 0.26, 0.04, 0.025, soft=4.0))
    cv.over('#f0e8e0', vm * 0.25)
    return fin(cv, 'steel')


def hz_dilution_cryostat_hall():
    cv = Canvas(7309)
    K.interior(cv, '#14161b', '#3c4049', cx=0.5, cy=0.40)
    cv.add('#2a3040', band(0.86, 1.2) * 0.4)
    cx = 0.5
    cv.shape(flines([[(cx - 0.18, 0.0), (cx - 0.18, 0.12)], [(cx + 0.18, 0.0), (cx + 0.18, 0.12)]], 0.018), '#8a8e96',
             bevel=0.006, gloss=0.4, shadow=0, outline=0.6)
    plates = [(0.12, 0.31), (0.27, 0.26), (0.41, 0.21), (0.54, 0.165), (0.655, 0.12)]
    for i, (y, r) in enumerate(plates):
        if i > 0:
            yp, rp = plates[i - 1]
            rods = []
            for f in (-0.75, 0.0, 0.75):
                rods.append(((cx + f * r * 0.9, yp + 0.03), (cx + f * r * 0.9, y)))
            cv.shape(flines(rods, 0.014), '#d8a838', bevel=0.005, gloss=0.6, shadow=0, outline=0.6, ow=0.008)
            cv.shape(flines([[(cx - r * 0.42, yp + 0.03), (cx - r * 0.36, y)], [(cx + r * 0.40, yp + 0.03), (cx + r * 0.34, y)]], 0.012),
                     '#c8682e', bevel=0.004, gloss=0.6, shadow=0, outline=0.6, ow=0.008)
        k = 0.22
        th = 0.026
        under = union(ell(cx, y + th, r, r * k), rect(cx - r, y, cx + r, y + th))
        cv.shape(under, hgrad('#b88a2a', '#5a3c10', cx - r, cx + r), bevel=0.006, gloss=0.4, shadow=0.3, outline=0.7)
        cv.shape(ell(cx, y, r, r * k), rgrad(cx - r * 0.3, y - r * k * 0.4, r * 1.2, '#fff0a8', '#c89430'), bevel=0.01, gloss=0.7,
                 shadow=0, outline=0.6)
    # mixing chamber and the cold at the bottom
    mc = union(rect(cx - 0.035, 0.68, cx + 0.035, 0.75), ell(cx, 0.75, 0.035, 0.012))
    cv.shape(mc, cylv('#d0703a', cx - 0.035, cx + 0.035), bevel=0.006, gloss=0.5, shadow=0.2, outline=0.65, grad=0)
    sf = snowflake(cx, 0.84, 0.065, 0.016)
    cv.glow(sf, '#8fd8ff', 0.04, 0.9)
    cv.shape(sf, '#ffffff', bevel=0.004, gloss=0.5, shadow=0, outline=0.6, ow=0.008)
    return fin(cv, 'steel')


def hz_despun_docking_hub():
    cv = Canvas(7311)
    cv.fill(vgrad('#020309', '#0a0e1a'))
    starfield(cv, 30, 0.8, big=0)
    moon_ball(cv, 0.0, 1.04, 0.32, light=(-0.4, -0.85, 0.35))
    cx, cy, R, k, tl = 0.43, 0.54, 0.31, 0.46, -35
    tube = 0.044
    wheel(cv, cx, cy, R, k=k, tilt=tl, tube=tube, col='#c4ccd6', spokes=0, hub=0, win='#ffd890', nwin=7, backdark=0.4)
    # the spinning spokes are a blur
    disc = rot(ell(cx, cy, R - tube, (R - tube) * k), tl, cx, cy)
    cv.over('#b8c4d0', disc * 0.12)
    sp = Z()
    for a in np.arange(0, 360, 30):
        sp = union(sp, line([(cx, cy), E_pt(cx, cy, R - tube, (R - tube) * k, a, tl)], 0.012, soft=2.0))
    cv.over('#c8d0da', blur(sp, 0.006) * 0.4)
    # speed marks along the rim
    for (a0, a1) in ((20, 70), (200, 250)):
        sm = Z()
        for dr in (0.065, 0.09):
            pts = [E_pt(cx, cy, R + dr, (R + dr) * k + dr * 0.3, a0 + (a1 - a0) * i / 12.0, tl) for i in range(13)]
            sm = union(sm, line(pts, 0.009, soft=1.0))
        cv.add('#9fb8d8', sm * 0.55)
    # the despun hub: a stationary cylinder on the axis, toward the viewer
    ax = 90 + tl
    P = rotf(cx, cy, ax)
    cyl = poly(stadium(P, -0.04, 0.27, 0.05))
    cv.shape(cyl, agrad('#f0f2f4', '#5a6068', ax - 90 + 180), bevel=0.03, gloss=0.5, shadow=0.3, outline=0.75)
    for u in (0.04, 0.11, 0.18):
        glowdot(cv, *P(u, -0.03), 0.009, '#ffb040', g=2.5, strength=0.9)
    port = rot(ell(*P(0.26, 0), 0.034, 0.055), tl, *P(0.26, 0))
    cv.shape(port, '#3a3e46', bevel=0.012, depth=-1, gloss=0.4, shadow=0, outline=0.6)
    for v in (-0.05, 0.05):
        glowdot(cv, *P(0.265, v), 0.008, '#ffc040', g=2.5, strength=1.0)
    # a small ship coming in along the axis
    sx, sy = P(0.41, 0)
    tug(cv, sx, sy, 0.17, ang=ax + 180, col='#e8ecf0', stripe='#e0a030', plume=None, lights='#ffb040')
    return fin(cv, 'steel')


def hz_spin_nursery():
    cv = Canvas(7312)
    base, curve = 0.80, 1.55
    cv.fill(vgrad('#cfe2f2', '#f6eed6', 0.0, 0.85))
    # the window strip overhead, curving with the ring
    yt = smile_floor(XN, 0.22, curve * 0.7)
    win = np.clip((YN - (yt - 0.10)) * U / 2, 0, 1) * np.clip((yt - YN) * U / 2, 0, 1)
    cv.over(hgrad('#8ec4f0', '#b4dcf8', 0.0, 1.0), win * 0.95)
    cv.add('#ffffff', np.clip(1 - np.abs(YN - (yt - 0.05)) / 0.012, 0, 1) * win * 0.5)
    frm = np.clip(1 - np.abs(YN - yt) / 0.008, 0, 1) + np.clip(1 - np.abs(YN - (yt - 0.10)) / 0.008, 0, 1)
    cv.over('#e8eef4', np.clip(frm, 0, 1) * 0.9)
    # the floor rising to both sides
    fl = blur((YN > smile_floor(XN, base, curve)).astype(np.float32), 0.002)
    n = noise(cv.rng, 10, 2)
    cv.shape(fl, np.clip(vgrad('#f4e2a8', '#d8b870', 0.4, 1.0) * (0.92 + 0.16 * n[..., None]), 0, 1), bevel=0, shadow=0, outline=0.5,
             grad=0)
    rug = ell(0.5, base + 0.07, 0.36, 0.07) * fl
    cv.over('#b8d8f0', rug * 0.8)
    cv.over('#ffffff', np.clip(ell(0.5, base + 0.07, 0.30, 0.05) - ell(0.5, base + 0.07, 0.28, 0.042), 0, 1) * 0.7)
    # a warm lamp glow over the cradle
    cv.add('#fff0b0', rgrad(0.5, 0.55, 0.32, '#806c30', '#000000')[..., 0] * 0.6)
    # the spin arrow
    am = arrow_arc(0.5, 1.05, 0.74, 0.74, 252, 290, 0.03)
    cv.shape(am, '#6aa8e8', bevel=0.01, gloss=0.5, shadow=0.2, outline=0.6)
    # the cradle
    cx, cb = 0.5, 0.83
    rk = arc(cx, cb - 0.13, 0.25, 0.13, 35, 145, 0.028)
    cv.shape(rk, '#e8d8b8', bevel=0.01, gloss=0.4, shadow=0.4, outline=0.65)
    cv.shape(flines([[(cx - 0.16, cb - 0.04), (cx - 0.13, cb - 0.15)], [(cx + 0.16, cb - 0.04), (cx + 0.13, cb - 0.15)]], 0.026),
             '#ece2cc', bevel=0.008, gloss=0.4, shadow=0, outline=0.6)
    bk = rrect(cx - 0.21, cb - 0.29, cx + 0.21, cb - 0.12, 0.06)
    cv.shape(bk, '#fbfaf6', bevel=0.03, gloss=0.4, shadow=0.35, outline=0.7)
    cv.over('#e6e0d4', rects([(cx - 0.18 + i * 0.045, cb - 0.25, cx - 0.168 + i * 0.045, cb - 0.15) for i in range(9)]) * bk * 0.7)
    bl = rrect(cx - 0.12, cb - 0.33, cx + 0.20, cb - 0.25, 0.04)
    cv.shape(bl, '#ffd860', bevel=0.025, gloss=0.4, shadow=0.15, outline=0.6)
    cv.shape(ell(cx - 0.11, cb - 0.31, 0.06, 0.035), '#a8d4f4', bevel=0.02, gloss=0.5, shadow=0, outline=0.55)
    hood = ell(cx - 0.17, cb - 0.29, 0.085, 0.13) * (YN < cb - 0.27)
    cv.shape(hood, '#f4f0e6', bevel=0.03, gloss=0.4, shadow=0.25, outline=0.7)
    cv.over('#a8d4f4', np.clip(hood - shift(hood, 0.012, 0.012), 0, 1) * 0.8)
    return fin(cv, 'steel')


def hz_tether_momentum_bank():
    cv = Canvas(7314)
    cv.fill(vgrad('#020309', '#0a1226'))
    starfield(cv, 25, 0.7, big=0)
    earth(cv, 0.5, 1.78, 0.93, light=(-0.3, -0.9, 0.3), amb=0.05)
    px, py = 0.5, 0.31
    post = union(rect(px - 0.022, py, px + 0.022, 0.80), rrect(px - 0.13, 0.785, px + 0.13, 0.845, 0.016))
    cv.shape(post, hgrad('#f0f4f8', '#6a7484', px - 0.13, px + 0.13), bevel=0.012, gloss=0.6, shadow=0.35, outline=0.7)
    L_, R_ = (0.17, 0.36), (0.83, 0.26)
    pans = [(L_, 0.62, 0.088), (R_, 0.52, 0.088)]
    for (e, y, r) in pans:
        cv.shape(flines([[e, (e[0] - r * 0.9, y)], [e, (e[0] + r * 0.9, y)]], 0.007), '#c8ccd2', bevel=0, shadow=0, outline=0.45,
                 ow=0.006)
    beam = line([L_, R_], 0.028)
    cv.shape(beam, vgrad('#ffffff', '#8a96a6', 0.24, 0.38), bevel=0.012, gloss=0.6, shadow=0.35, outline=0.75)
    hatch = Z()
    for i in range(24):
        t = (i + 0.5) / 24.0
        x = L_[0] + (R_[0] - L_[0]) * t
        y = L_[1] + (R_[1] - L_[1]) * t
        hatch = union(hatch, line([(x - 0.008, y - 0.016), (x + 0.008, y + 0.016)], 0.005, soft=1.0))
    cv.over('#6a7484', hatch * beam * 0.5)
    for e in (L_, R_):
        cv.shape(ell(e[0], e[1], 0.02), '#e0b040', bevel=0.008, gloss=0.7, shadow=0, outline=0.6)
    cv.shape(ell(px, py, 0.042), rgrad(px - 0.012, py - 0.012, 0.06, '#fff0a0', '#b88a20'), bevel=0.016, gloss=0.8, shadow=0.3,
             outline=0.7)
    # pans: the capsule on one, the lightning on the other
    for (e, y, r) in pans:
        pm = ell(e[0], y, r, r * 0.45) * (YN > y - 0.002)
        cv.shape(union(pm, ell(e[0], y, r, r * 0.16)), '#d8a838', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.7)
        cv.shape(ell(e[0], y, r, r * 0.16), '#f6dc80', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    capsule(cv, L_[0], 0.555, 0.12, ang=90, sh=0.2)
    bm = bolt_m(R_[0], 0.435, 0.15)
    cv.glow(bm, '#3fa8ff', 0.05, 1.0)
    cv.shape(bm, '#7fd4ff', bevel=0.012, gloss=0.8, shadow=0, outline=0.7)
    cv.add('#ffffff', bolt_m(R_[0], 0.435, 0.09) * 0.5)
    return fin(cv, 'steel')


def hz_tether_ropewalk():
    cv = Canvas(7315)
    cv.fill(vgrad('#010206', '#07090f'))
    starfield(cv, 30, 0.8, big=0)
    cy, x0, x1 = 0.58, 0.26, 0.64
    rd, fr, fk = 0.19, 0.30, 0.33
    # stand
    cv.shape(flines([[(x0, cy), (x0 - 0.10, 0.92)], [(x0, cy), (x0 + 0.08, 0.92)], [(x1, cy), (x1 + 0.09, 0.90)]], 0.03), '#4a5058',
             bevel=0.01, gloss=0.3, shadow=0.3, outline=0.65)
    # far flange
    cv.shape(ell(x1, cy, fr * fk, fr), agrad('#8a929c', '#3a4048', 20), bevel=0.02, gloss=0.3, shadow=0.3, outline=0.7)
    # the drum wound with net-like cable
    drum = union(rect(x0, cy - rd, x1, cy + rd), ell(x1, cy, rd * fk, rd))
    col = cylh('#d8dde4', cy - rd, cy + rd, spec=0.45)
    nm = mesh(26, 0.16)
    col = col * (1 - 0.45 * nm[..., None])
    cv.shape(drum, col, bevel=0.008, gloss=0.2, shadow=0.3, outline=0.7, grad=0)
    cv.over('#5a626c', rects([(x0, cy - rd + i * 0.0475, x1, cy - rd + i * 0.0475 + 0.004) for i in range(1, 8)]) * drum * 0.35)
    # the loose end trailing up and away into black space
    path = cbez((0.56, cy - rd + 0.01), (0.70, cy - rd - 0.10), (0.78, 0.20), (1.02, 0.02), 30)
    rb = blade(path, 0.06, 0.03)
    fade = np.clip(1 - (0.58 - YN) / 0.75 * 0.6, 0.35, 1)
    rcol = full3('#e4e8ee') * fade[..., None]
    cv.shape(rb, rcol, bevel=0.006, gloss=0.4, shadow=0, outline=0.6, grad=0)
    holes = rb * (1 - mesh(30, 0.22, 25))
    cv.over('#0a0c12', holes * 0.75)
    glint(cv, 0.73, 0.235, 0.045, '#ffffff', 0.6)
    # near flange with its hub
    fm = ell(x0, cy, fr * fk, fr)
    cv.shape(fm, agrad('#e4e8ee', '#5a626c', 25), bevel=0.03, gloss=0.6, shadow=0.35, outline=0.75)
    cv.shape(ell(x0, cy, fr * fk * 0.38, fr * 0.38), '#3a4048', bevel=0.012, depth=-1, gloss=0.4, shadow=0, outline=0.5)
    cv.shape(ell(x0, cy, fr * fk * 0.18, fr * 0.18), '#a8b0ba', bevel=0.008, gloss=0.6, shadow=0, outline=0.5)
    for a in range(0, 360, 60):
        bx, by = E_pt(x0, cy, fr * fk * 0.7, fr * 0.7, a)
        cv.shape(ell(bx, by, 0.008, 0.014), '#e8ecf0', bevel=0.004, gloss=0.6, shadow=0, outline=0.4, ow=0.006)
    return fin(cv, 'steel')


def hz_cometary_nitrogen_still():
    cv = Canvas(7316)
    cv.fill(vgrad('#03040a', '#0b0f1c'))
    starfield(cv, 25, 0.7, big=0)
    # the small comet behind
    hx, hy = 0.70, 0.17
    d = np.sqrt((XN - hx) ** 2 + (YN - hy) ** 2)
    tail = poly([(hx, hy - 0.02), (0.10, 0.02), (0.08, 0.14), (hx, hy + 0.025)], soft=1.0)
    cv.add('#d8f0ff', blur(tail, 0.025) * np.clip(1 - d / 0.65, 0, 1) * 0.7)
    cv.glow(ell(hx, hy, 0.03), '#bfefff', 0.04, 0.9)
    cv.add('#ffffff', ell(hx, hy, 0.018, soft=1.0))
    # the pot still: onion pot on a heater, helmet, swan neck
    cv.shape(rrect(0.16, 0.74, 0.50, 0.88, 0.02), '#454b55', bevel=0.016, gloss=0.3, shadow=0.4, outline=0.7)
    cv.add('#ff8a30', rect(0.20, 0.79, 0.46, 0.81) * 0.8)
    cv.glow(rect(0.20, 0.79, 0.46, 0.81), '#ff7a20', 0.02, 0.4)
    pot = union(ell(0.33, 0.60, 0.17, 0.155), ell(0.33, 0.70, 0.13, 0.06))
    cg = rgrad(0.26, 0.52, 0.24, '#ffc89a', '#8a3a12')
    cv.shape(pot, cg, bevel=0.04, gloss=0.6, shadow=0.35, outline=0.75)
    cv.over('#7a3410', np.clip(ell(0.33, 0.62, 0.17, 0.03) - ell(0.33, 0.615, 0.17, 0.022), 0, 1) * pot * 0.6)
    cv.shape(poly([(0.29, 0.46), (0.37, 0.46), (0.355, 0.36), (0.305, 0.36)]), '#c86a30', bevel=0.012, gloss=0.5, shadow=0.2,
             outline=0.7)
    cv.shape(ell(0.33, 0.32, 0.065, 0.055), rgrad(0.31, 0.30, 0.08, '#ffc89a', '#9a4416'), bevel=0.02, gloss=0.7, shadow=0.2,
             outline=0.7)
    neck = flines([qbez((0.37, 0.30), (0.56, 0.24), (0.72, 0.38))], 0.026)
    cv.shape(neck, '#d07a3a', bevel=0.01, gloss=0.6, shadow=0.25, outline=0.7)
    # the worm: a coiled pipe, back strands first
    wx, y0, y1, rr = 0.72, 0.38, 0.66, 0.085
    pts = []
    for i in range(121):
        t = i / 120.0
        a = t * math.pi * 2 * 3.5
        pts.append((wx + rr * math.cos(a), y0 + (y1 - y0) * t + 0.022 * math.sin(a), math.sin(a)))
    back = [[(p[0], p[1]) for p in pts[i:i + 2]] for i in range(120) if pts[i][2] < 0]
    front = [[(p[0], p[1]) for p in pts[i:i + 2]] for i in range(120) if pts[i][2] >= 0]
    cv.shape(flines(back, 0.022), '#7a3a16', bevel=0.006, gloss=0.3, shadow=0, outline=0.6)
    cv.shape(flines(front, 0.024), '#e08848', bevel=0.008, gloss=0.7, shadow=0.2, outline=0.7)
    cv.shape(flines([[(wx + rr, y1), (wx + rr * 0.3, 0.70), (wx, 0.71)]], 0.018), '#c06a30', bevel=0.006, gloss=0.5, shadow=0,
             outline=0.65)
    # the drip and the flask
    dm = drop_m(wx, 0.755, 0.014)
    cv.shape(dm, '#e8fff0', bevel=0.006, gloss=0.9, shadow=0, outline=0.5)
    fm = poly([(wx - 0.035, 0.80), (wx + 0.035, 0.80), (wx + 0.035, 0.83), (wx + 0.11, 0.905), (wx - 0.11, 0.905), (wx - 0.035, 0.83)])
    cv.shape(fm, '#d8eef6', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.7)
    lq = fm * (YN > 0.855)
    cv.glow(lq, '#6af0a0', 0.03, 0.6)
    cv.over('#5ce090', lq * 0.92)
    cv.add('#ffffff', ell(wx - 0.05, 0.875, 0.008, 0.016, soft=1.5) * 0.6)
    cv.over('#f4ffff', np.clip(blur(lq * (YN < 0.87), 0.006) * 2, 0, 1) * 0.3)
    return fin(cv, 'steel')


# ============================================================== WONDERS
# ------------------------------------------------------------ Selenopolis
def hz_selenopolis():
    cv = Canvas(7308)
    if ICON:
        _seleno_icon(cv)
    else:
        _seleno_wide(cv)
    return fin(cv, 'gold', 'gold')


def _seleno_icon(cv):
    hz = 0.66
    cv.fill(vgrad('#010208', '#070b18', 0, hz))
    starfield(cv, 25, 0.7, big=0)
    earth(cv, 0.74, 0.25, 0.13, light=(-0.75, -0.35, 0.55), amb=0.04)
    lunar_ground(cv, hz, near='#8e8c86', far='#5e5d58', ncr=3)
    glass_dome(cv, 0.30, 0.75, 0.15, 0.10, lit='#ffc860')
    glass_dome(cv, 0.71, 0.74, 0.14, 0.095, lit='#ffc860')
    spire(cv, 0.50, 0.80, 0.62, 0.08)
    glass_dome(cv, 0.20, 0.87, 0.18, 0.15, lit='#ffc860')
    glass_dome(cv, 0.81, 0.87, 0.17, 0.14, lit='#ffc860')
    glass_dome(cv, 0.50, 0.905, 0.15, 0.10, lit='#ffc860')


def _seleno_wide(cv):
    rng = cv.rng
    hz = 0.60
    cv.fill(vgrad('#010207', '#070a16', 0, hz))
    starfield(cv, 40, 0.45, big=1)
    # the crescent Earth high in the sky, lit by the dawn Sun at the left
    earth(cv, 0.97, 0.15, 0.085, light=(-0.9, 0.10, -0.50), amb=0.06)
    # the dawn Sun just above the horizon, beyond the left edge
    sx, sy = -0.20, hz - 0.03
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    cv.add('#ffcc70', np.clip(1 - d / 0.55, 0, 1) ** 2.5 * 0.55)
    sunstar(cv, sx, sy, 0.012, col='#fff6e0', glow='#ffd890', spikes=4, slen=0.30, sw=0.0035, halo=5, strength=1.0, rot0=0)
    # far hills, sunlit on their sunward faces
    xs = np.linspace(XMIN - 0.05, XMAX + 0.05, 60)
    prof = hz - 0.012 - 0.03 * (np.sin(xs * 7.0) * 0.5 + 0.5) * np.clip(0.6 - xs, 0, 1)
    pts = [(x, y) for x, y in zip(xs, prof)] + [(XMAX + 0.05, hz + 0.02), (XMIN - 0.05, hz + 0.02)]
    cv.over('#4a4844', poly(pts, soft=1.0))
    # the crater wall at the right, its inner face golden in the dawn light, cut into terraces
    wx = np.linspace(0.52, 1.32, 40)
    wy = np.interp(wx, [0.52, 0.66, 0.80, 0.95, 1.10, 1.32], [hz + 0.004, hz - 0.08, 0.37, 0.30, 0.275, 0.29])
    wy = wy + np.where(wx > 0.70, 0.012 * np.sin(wx * 41.0) + 0.008 * np.sin(wx * 97.0 + 1.0), 0.0)
    wall_pts = [(x, y) for x, y in zip(wx, wy)] + [(1.32, hz + 0.01)]
    wm = poly(wall_pts, soft=1.0)
    wn = noise(rng, 18, 3)
    wcol = vgrad('#9a8466', '#c8b08a', 0.27, hz) * (0.85 + 0.3 * wn[..., None])
    cv.over(np.clip(wcol, 0, 1), wm)
    cv.add('#ffe6b0', np.clip(wm - shift(wm, 0.0, 0.012), 0, 1) * 0.6)
    for k, y in enumerate((0.345, 0.405, 0.465, 0.525)):
        ledge = band(y, y + 0.007) * wm * shift(wm, 0, 0.03)
        riser = band(y + 0.007, y + 0.032) * wm * shift(wm, 0, 0.04)
        cv.over('#5e5244', riser * 0.9)
        cv.over('#e8d6b0', ledge * 0.9)
        wins = rects([(x, y + 0.012, x + 0.018, y + 0.027) for x in np.arange(0.62 + k * 0.03, XMAX + 0.05, 0.032)])
        cv.add('#ffd27a', wins * riser * 0.95)
        cv.glow(wins * riser, '#ffc060', 0.01, 0.4)
    # the plain
    lunar_ground(cv, hz, near='#8c8880', far='#5c5a54', ncr=4, warm='#fff2e0', rim=0.15)
    cv.add('#ffcf7a', band(hz, 1.2) * hgrad('#806030', '#000000', XMIN, 0.7)[..., 0] * 0.5)
    # long shadows of the tower and the domes, stretching away from the Sun
    cv.mul(blur(poly([(0.50, 0.70), (XMAX + 0.1, 0.705), (XMAX + 0.1, 0.716), (0.52, 0.708)]), 0.003), 0.55)
    domes = [(0.09, 0.665, 0.07, 0.05), (0.38, 0.662, 0.08, 0.055), (0.77, 0.66, 0.075, 0.05), (0.24, 0.685, 0.11, 0.075),
             (0.63, 0.685, 0.11, 0.075), (-0.07, 0.69, 0.06, 0.04), (0.92, 0.69, 0.07, 0.045)]
    domes.sort(key=lambda t: t[1])
    for (x, b, rx, ry) in domes:
        cv.mul(blur(poly([(x, b - ry * 0.3), (x + rx * 4.5, b - ry * 0.05), (x + rx * 4.5, b + ry * 0.12), (x, b + ry * 0.12)]), 0.006),
               0.45)
    # connecting tubes
    tubes = rects([(0.09, 0.655, 0.24, 0.668), (0.24, 0.675, 0.63, 0.688), (0.63, 0.66, 0.77, 0.672), (0.77, 0.68, 0.92, 0.692)])
    cv.shape(tubes, '#b8b4ac', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5, ow=0.004)
    cv.add('#ffd27a', rects([(x, 0.678, x + 0.008, 0.684) for x in np.arange(0.27, 0.62, 0.02)]) * 0.7)
    for (x, b, rx, ry) in domes[:3]:
        glass_dome(cv, x, b, rx, ry)
    spire(cv, 0.50, 0.70, 0.62, 0.065)
    for (x, b, rx, ry) in domes[3:]:
        glass_dome(cv, x, b, rx, ry)
    glass_dome(cv, 0.45, 0.735, 0.15, 0.095)
    cv.mul(blur(poly([(0.45, 0.715), (XMAX + 0.1, 0.74), (XMAX + 0.1, 0.76), (0.45, 0.745)]), 0.008), 0.35)
    # the ramp in the foreground with walkers in suits
    rp = poly([(XMIN - 0.05, 0.985), (0.24, 0.835), (0.30, 0.845), (0.30, 0.865), (XMIN - 0.05, 1.03)])
    cv.mul(blur(shift(rp, 0.06, 0.03), 0.01), 0.5)
    cv.shape(rp, vgrad('#a8a49c', '#6a6862', 0.83, 1.0), bevel=0.006, gloss=0.3, shadow=0, outline=0.6, grad=0)
    top_edge = line([(XMIN - 0.05, 0.985), (0.24, 0.835), (0.30, 0.845)], 0.004)
    cv.add('#ffe0a0', top_edge * 0.7)
    def ramp_y(x):
        return 0.985 + (x - (XMIN - 0.05)) * (0.835 - 0.985) / (0.24 - (XMIN - 0.05))
    rail = flines([[(XMIN - 0.05, ramp_y(XMIN - 0.05) - 0.055), (0.24, ramp_y(0.24) - 0.05), (0.30, 0.795)]], 0.004)
    posts = flines([[(x, ramp_y(x)), (x, ramp_y(x) - 0.053)] for x in np.arange(-0.24, 0.24, 0.06)], 0.004)
    cv.shape(union(rail, posts), '#c8c8c4', bevel=0, shadow=0, outline=0.4, ow=0.003)
    cv.shape(rrect(0.27, 0.77, 0.33, 0.845, 0.01), '#d8d6d0', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    cv.add('#ffd27a', rect(0.285, 0.785, 0.315, 0.83) * 0.8)
    for (x, s, st) in ((-0.10, 0.105, 0.22), (0.02, 0.10, -0.18), (0.13, 0.095, 0.2)):
        yb = ramp_y(x)
        cv.mul(blur(poly([(x, yb - 0.004), (x + 0.16, yb - 0.02), (x + 0.16, yb - 0.012), (x, yb + 0.004)]), 0.003), 0.45)
        suit(cv, x, yb, s, d=1, arm=20, arm2=-20, stride=st, rim='#ffd890')


# ------------------------------------------------------------ Tranquillity Helium Works
def hz_tranquillity_helium_works():
    cv = Canvas(7310)
    if ICON:
        _tranq_icon(cv)
    else:
        _tranq_wide(cv)
    return fin(cv, 'gold', 'gold')


def sep_tower(cv, x, base, h, w, steel='#cdc6b6'):
    """Helium separation column: a steel cylinder with frosted cryogenic pipes hugging it."""
    rng = cv.rng
    body = union(rect(x - w / 2, base - h, x + w / 2, base), ell(x, base, w / 2, w * 0.14))
    cv.mul(blur(poly([(x, base), (x + h * 1.1, base + h * 0.05), (x + h * 1.1, base + h * 0.09), (x, base + w * 0.12)]), 0.004), 0.5)
    pw = max(0.004, w * 0.22)
    pipes, braces = [], []
    for off in (-0.66, 0.66):
        px = x + off * w
        pipes.append([(px, base), (px, base - h * 0.70), (x + off * w * 0.35, base - h * 0.77)])
        for f in (0.18, 0.42):
            braces.append([(x + off * w * 0.45, base - h * f), (px, base - h * f)])
    pm = flines(pipes, pw)
    cv.shape(union(pm, flines(braces, pw * 0.6)), '#9aa0a8', bevel=0.003, gloss=0.4, shadow=0, outline=0.55, ow=0.004)
    cv.glow(pm, '#cfe8ff', pw * 1.2, 0.3)
    cv.over('#f6faff', pm * np.clip((noise(rng, 60, 2) - 0.25) * 3, 0, 1) * 0.9)
    cv.shape(body, cylv(steel, x - w / 2, x + w / 2, hl=0.22, spec=0.45), bevel=0.004, gloss=0.3, shadow=0, outline=0.6, ow=0.004,
             grad=0)
    cv.shape(ell(x, base - h, w / 2, w * 0.14), '#efe6d2', bevel=0.003, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    cv.over('#5e5a52', rects([(x - w / 2, base - h * f, x + w / 2, base - h * f + h * 0.02) for f in (0.25, 0.5, 0.75)]) * body * 0.6)
    cv.over('#ffffff', body * np.clip((noise(rng, 70, 2) - 0.55) * 3, 0, 1) * (YN > base - h * 0.3) * 0.7)
    cv.shape(rect(x - w * 0.62, base - h * 0.90, x + w * 0.62, base - h * 0.87), '#e8d8b0', bevel=0.002, gloss=0.4, shadow=0, outline=0.5,
             ow=0.003)
    glowdot(cv, x, base - h - w * 0.1, max(0.002, w * 0.08), '#ff6040', g=3)


def _landing_site(cv, fx, fy, k):
    """The old landing site, fenced off: the gold descent stage on four legs and a sun-bleached white flag."""
    def Q(x, y):
        return (fx + x * k, fy + y * k)
    fence = flines([[Q(-0.09, 0.012), Q(0.09, 0.012), Q(0.07, -0.022), Q(-0.07, -0.022), Q(-0.09, 0.012)]], 0.0022 * k)
    posts = [[Q(-0.09 + 0.18 * t, 0.012), Q(-0.09 + 0.18 * t, -0.006)] for t in np.linspace(0, 1, 7)]
    posts += [[Q(-0.07 + 0.14 * t, -0.022), Q(-0.07 + 0.14 * t, -0.036)] for t in np.linspace(0, 1, 6)]
    fence = union(fence, flines(posts, 0.0025 * k))
    cv.shape(fence, '#d8d4c8', bevel=0, gloss=0, shadow=0, outline=0.45, ow=0.002)
    lx, lb = 0.012, -0.006
    cv.mul(blur(poly([Q(lx, lb), Q(lx + 0.08, lb + 0.004), Q(lx + 0.08, lb + 0.010), Q(lx, lb + 0.006)]), 0.002), 0.5)
    legs = flines([[Q(lx - 0.012, lb - 0.014), Q(lx - 0.026, lb)], [Q(lx + 0.012, lb - 0.014), Q(lx + 0.026, lb)],
                   [Q(lx - 0.004, lb - 0.012), Q(lx - 0.008, lb + 0.002)], [Q(lx + 0.004, lb - 0.012), Q(lx + 0.008, lb + 0.002)]],
                  0.0026 * k)
    cv.shape(legs, '#c8b078', bevel=0, shadow=0, outline=0.45, ow=0.002)
    stage = poly([Q(lx - 0.016, lb - 0.024), Q(lx + 0.016, lb - 0.024), Q(lx + 0.019, lb - 0.016), Q(lx + 0.016, lb - 0.010),
                  Q(lx - 0.016, lb - 0.010), Q(lx - 0.019, lb - 0.016)])
    x0, _ = Q(lx - 0.02, 0)
    x1, _ = Q(lx + 0.02, 0)
    cv.shape(stage, hgrad('#ffe08a', '#a07818', x0, x1), bevel=0.003, gloss=0.6, shadow=0, outline=0.6, ow=0.002)
    cv.over('#5a4a20', poly([Q(lx - 0.016, lb - 0.018), Q(lx + 0.016, lb - 0.018), Q(lx + 0.016, lb - 0.016), Q(lx - 0.016, lb - 0.016)]) * 0.6)
    pads = ells([(Q(lx - 0.027, lb)[0], Q(0, lb)[1], 0.005 * k, 0.0018 * k), (Q(lx + 0.027, lb)[0], Q(0, lb)[1], 0.005 * k, 0.0018 * k)])
    cv.shape(pads, '#c8c0a8', bevel=0, shadow=0, outline=0.3, ow=0.002)
    pole = line([Q(-0.045, 0.0), Q(-0.045, -0.058)], 0.0022 * k)
    cv.shape(pole, '#e8e5de', bevel=0, shadow=0, outline=0.45, ow=0.002)
    cv.shape(poly([Q(-0.044, -0.058), Q(-0.014, -0.058), Q(-0.014, -0.041), Q(-0.044, -0.041)]), '#f4f2ec', bevel=0, gloss=0, shadow=0,
             outline=0.45, ow=0.002)
    cv.mul(blur(poly([Q(-0.045, 0.0), Q(0.005, 0.003), Q(0.005, 0.005), Q(-0.045, 0.002)]), 0.002), 0.4)


def _tranq_icon(cv):
    hz = 0.50
    cv.fill(vgrad('#010207', '#070a14', 0, hz))
    starfield(cv, 25, 0.6, big=0)
    lunar_ground(cv, hz, near='#8e8c86', far='#5e5d58', ncr=3)
    for (x, h) in ((0.64, 0.10), (0.74, 0.09), (0.84, 0.08)):
        cv.shape(rect(x - 0.018, hz + 0.01 - h, x + 0.018, hz + 0.01), cylv('#d8ccb0', x - 0.018, x + 0.018), bevel=0.004, gloss=0.3,
                 shadow=0, outline=0.6, grad=0)
    # the crawler's tracks running back to the horizon, and older passes
    tm = fpolys([[(0.25, 0.822), (0.25, 0.846), (0.00, 0.565), (0.00, 0.558)],
                 [(0.27, 0.795), (0.27, 0.812), (0.07, 0.548), (0.07, 0.543)],
                 [(0.60, 0.98), (0.70, 0.98), (0.98, 0.56), (0.975, 0.56)],
                 [(0.80, 0.98), (0.90, 0.98), (1.02, 0.60), (1.02, 0.59)]], soft=1.0)
    cv.mul(tm * band(hz + 0.005, 1.2), 0.42)
    crawler(cv, 0.55, 0.83, 0.66, d=1)


def _tranq_wide(cv):
    rng = cv.rng
    hz = 0.46
    cv.fill(vgrad('#010206', '#05080f', 0, hz))
    starfield(cv, 40, 0.45, big=1)
    lunar_ground(cv, hz, near='#8a8882', far='#56554f', ncr=5, warm='#fff4e2')
    cv.add('#ffd890', band(hz, 1.2) * hgrad('#503c18', '#000000', XMIN, XMAX)[..., 0] * 0.6)
    # the old landing site, far off at the left, fenced: the descent stage and a sun-bleached flag
    _landing_site(cv, -0.06, 0.53, 1.9)
    # the row of separation towers, receding to the right
    for i in range(9):
        t = i / 8.0
        x = 0.30 + t * 0.98
        b = 0.585 - t * 0.095
        h = 0.34 - t * 0.22
        w = 0.062 - t * 0.038
        sep_tower(cv, x, b, h, w)
    # tracks: the stripes left by many passes, converging on the horizon
    VP = (1.25, hz - 0.01)
    lanes = [-0.95, -0.62, -0.30, 0.02, 0.35, 0.70]
    for i, ax in enumerate(lanes):
        for sgn in (-1, 1):
            w0 = 0.022
            p0a, p0b = (ax + sgn * 0.05 - w0, 1.08), (ax + sgn * 0.05 + w0, 1.08)
            st = poly([p0a, p0b, (VP[0], VP[1] + sgn * 0.0015 + 0.001), (VP[0], VP[1] + sgn * 0.0015)], soft=1.0)
            cv.mul(st * band(hz + 0.01, 1.2), 0.32 if i % 2 == 0 else 0.22)

    def lane_pt(ax, y):
        t = (1.08 - y) / (1.08 - VP[1])
        return ax + (VP[0] - ax) * t
    for (ai, y, s) in ((4, 0.56, 0.15), (2, 0.65, 0.23), (0, 0.80, 0.38)):
        x = lane_pt(lanes[ai], y)
        crawler(cv, x, y, s, d=1, canglow=0.7)


# ------------------------------------------------------------ Whipple Ice Harbor
def hz_whipple_ice_harbor():
    cv = Canvas(7317)
    cv.fill(vgrad('#010206', '#050810'))
    starfield(cv, mw(25, 45), mw(0.7, 0.6), big=mw(0, 2))
    if ICON:
        _whipple(cv, 0.53, 0.47, 0.20, 0.34, 0.20, -14, icon=True)
        ice_block(cv, 0.64, 0.80, 0.13, ang=-10)
        cv.shape(line([(0.69, 0.77), (0.78, 0.725)], 0.009), '#c8ccd2', bevel=0, shadow=0, outline=0.5, ow=0.006)
        tug(cv, 0.84, 0.70, 0.13, ang=25, plume=None)
        return fin(cv, 'gold', 'gold')
    # the far Sun: only a bright star
    sunstar(cv, -0.12, 0.17, 0.008, col='#fff8ec', glow='#ffe0b0', spikes=4, slen=0.12, sw=0.0025, halo=5, strength=1.0, rot0=20)
    # the habitat the ice goes to
    wheel(cv, 1.14, 0.25, 0.05, k=0.4, tilt=-12, tube=0.008, col='#dfe4ea', spokes=4, hub=0.009, win='#ffd890', nwin=5)
    # the line of tugs carrying blocks away
    for i, t in enumerate(np.linspace(0, 1, 5)):
        x = 0.78 + t * 0.34
        y = 0.64 - t * 0.33 + 0.05 * math.sin(t * math.pi)
        s = 0.075 - t * 0.048
        ice_block(cv, x, y, s, ang=-8, glowk=0.25)
        tx, ty = x + s * 1.1, y - s * 0.55
        cv.shape(line([(x + s * 0.3, y - s * 0.15), (tx - s * 0.3, ty + s * 0.1)], max(0.0015, s * 0.05)), '#c8ccd2', bevel=0, shadow=0,
                 outline=0.3, ow=0.002)
        tug(cv, tx, ty, s * 1.0, ang=28, plume='#8fd0ff', pk=0.6)
    _whipple(cv, 0.42, 0.50, 0.25, 0.40, 0.25, -12, icon=False)
    return fin(cv, 'gold', 'gold')


def _whipple(cv, cx, cy, r, rx, ry, tl, icon=True):
    gw = mw(0.05, 0.016)
    angs = np.linspace(0, 360, 13)
    pts = [E_pt(cx, cy, rx, ry, a, tl) for a in angs]
    back = Z()
    front = Z()
    for i in range(12):
        a_mid = (angs[i] + angs[i + 1]) / 2
        m = truss(pts[i], pts[i + 1], gw)
        if math.sin(math.radians(a_mid)) < 0:
            back = union(back, m)
        else:
            front = union(front, m)
    cv.shape(back, '#8a7c66', bevel=0, gloss=0, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
    # struts from the ring to the nucleus (behind)
    struts = Z()
    for a in (200, 250, 300, 340):
        p = E_pt(cx, cy, rx, ry, a, tl)
        q = (cx + (p[0] - cx) * 0.55, cy + (p[1] - cy) * 0.55)
        struts = union(struts, truss(p, q, gw * 0.7))
    cv.shape(struts, '#8a7e6a', bevel=0, gloss=0, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
    if not icon:
        # extra gantries reaching out of the frame
        g2 = union(truss(E_pt(cx, cy, rx, ry, 300, tl), (cx + 0.18, -0.05), gw),
                   truss(E_pt(cx, cy, rx, ry, 160, tl), (XMIN - 0.05, 0.92), gw),
                   truss(E_pt(cx, cy, rx, ry, 200, tl), (XMIN - 0.05, 0.30), gw))
        cv.shape(g2, '#6e6454', bevel=0, gloss=0, shadow=0, outline=0.5, ow=0.003)
    cv.glow(ell(cx, cy, r * 1.1), '#a8d8ff', r * 0.2, 0.12)
    m = comet_nucleus(cv, cx, cy, r, seed=5, light=(-0.8, -0.4), ang=15, col='#28282c', ice_k=0.3)
    # clean cuts where blocks have been taken: bright blue-white faces
    cuts = [(cx + r * 0.35, cy + r * 0.25, r * 0.30), (cx - r * 0.15, cy + r * 0.55, r * 0.22)]
    if not icon:
        cuts.append((cx + r * 0.65, cy - r * 0.25, r * 0.20))
    for (x, y, s) in cuts:
        face = poly([(x - s * 0.5, y - s * 0.35), (x + s * 0.5, y - s * 0.45), (x + s * 0.5, y + s * 0.35), (x - s * 0.5, y + s * 0.45)])
        side = poly([(x - s * 0.5, y - s * 0.35), (x - s * 0.75, y - s * 0.20), (x - s * 0.75, y + s * 0.55), (x - s * 0.5, y + s * 0.45)])
        cv.over('#7fb8dc', side * m * 0.95)
        cv.glow(face * m, '#9fe0ff', s * 0.4, 0.5)
        cv.over('#e4f6ff', face * m * 0.95)
        cv.over('#ffffff', np.clip(face - shift(face, 0.0, mw(0.012, 0.004)), 0, 1) * m * 0.6)
    if not icon:
        # cutting machines at work on the cut faces
        for (x, y, s) in cuts:
            mx, my = x + s * 0.55, y - s * 0.6
            cv.shape(rrect(mx - 0.022, my - 0.014, mx + 0.022, my + 0.014, 0.004), '#e0a030', bevel=0.004, gloss=0.5, shadow=0.3,
                     outline=0.6, ow=0.003)
            cv.shape(line([(mx - 0.01, my + 0.012), (x + s * 0.3, y - s * 0.4)], 0.004), '#6a6e76', bevel=0, shadow=0, outline=0.4,
                     ow=0.002)
            glowdot(cv, x + s * 0.3, y - s * 0.4, 0.004, '#bfe8ff', g=5, strength=1.0)
    cv.shape(front, '#c8b490', bevel=0, gloss=0, shadow=0.2, outline=0.6, ow=mw(0.009, 0.003))
    cv.add('#ffe8b0', front * 0.15)
    # floodlights on the ring
    for a in ((40, 140, 230, 320) if icon else (20, 70, 120, 160, 215, 260, 300, 340)):
        lx, ly = E_pt(cx, cy, rx, ry, a, tl)
        floodlight(cv, lx, ly, cx, cy, r * 0.30, col='#ffdf9a', k=mw(0.06, 0.045), dot=mw(0.016, 0.006))
    # the pools of floodlight on the surface
    for a in ((40, 320) if icon else (20, 120, 215, 300)):
        lx, ly = E_pt(cx, cy, rx, ry, a, tl)
        px, py = cx + (lx - cx) * 0.42, cy + (ly - cy) * 0.42
        cv.add('#ffe6b0', blur(ell(px, py, r * 0.22, r * 0.16), r * 0.08) * m * 0.30)


# ------------------------------------------------------------ Lunar and Planetary Institute
def hz_lunar_and_planetary_institute():
    cv = Canvas(7313)
    if ICON:
        _lpi_icon(cv)
    else:
        _lpi_room(cv)
    return fin(cv, 'silver', 'silver')


def _lpi_icon(cv):
    K.sky(cv, 'day', ground='#5f9a4a', horizon=0.76, clouds=0.3)
    K.tree(cv, 0.86, 0.70, 0.28, kind='round', leaf='#3f7a3a')
    # the low institute building
    cv.shape(rect(0.08, 0.44, 0.92, 0.76), vgrad('#e6d0a8', '#b89a70', 0.44, 0.76), bevel=0.012, gloss=0.2, shadow=0.35, outline=0.7)
    cv.shape(rect(0.06, 0.40, 0.94, 0.46), '#f6f4ee', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.7)
    gl = rect(0.12, 0.51, 0.88, 0.63)
    cv.shape(gl, vgrad('#3a5a7a', '#1e3048', 0.51, 0.63), bevel=0.004, depth=-1, gloss=0.6, shadow=0, outline=0.55)
    cv.add('#b8d8f0', poly([(0.14, 0.63), (0.22, 0.51), (0.27, 0.51), (0.19, 0.63)]) * gl * 0.35)
    cv.add('#b8d8f0', poly([(0.50, 0.63), (0.58, 0.51), (0.61, 0.51), (0.53, 0.63)]) * gl * 0.3)
    cv.over('#e6d0a8', rects([(x, 0.51, x + 0.012, 0.63) for x in np.arange(0.20, 0.88, 0.085)]) * 0.95)
    cv.shape(rect(0.40, 0.64, 0.56, 0.76), '#2a3a50', bevel=0.004, depth=-1, gloss=0.5, shadow=0, outline=0.6)
    cv.shape(rect(0.36, 0.635, 0.60, 0.66), '#f6f4ee', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    cv.over('#cfcac0', band(0.76, 0.80) * rect(0.08, 0.76, 0.92, 0.80) * 0.8)
    # the Moon globe on its plinth in front
    cv.shape(union(rect(0.20, 0.72, 0.36, 0.90), rect(0.18, 0.70, 0.38, 0.73)), vgrad('#fbfaf6', '#c8c4ba', 0.70, 0.90), bevel=0.012,
             gloss=0.4, shadow=0.45, outline=0.7)
    cv.shape(rect(0.265, 0.665, 0.295, 0.705), '#9aa0a8', bevel=0.006, gloss=0.5, shadow=0, outline=0.6)
    moon_ball(cv, 0.28, 0.57, 0.11, light=(-0.6, -0.7, 0.5), amb=0.25, col='#c4c2bc', mare=0.45, ncr=6)
    cv.add('#ffffff', ell(0.245, 0.53, 0.03, 0.02, soft=3.0) * 0.35)


def _lpi_room(cv):
    rng = cv.rng
    VX, VY, SX, SY = 0.5, 0.33, 0.42, 0.25

    def W(Xr, Yr, s):
        return (VX + Xr * SX * s, VY + Yr * SY * s)

    def quad(Xr0, Yr0, s0, Xr1, Yr1, s1, axis):
        """Quad on a room surface: axis 'x' = wall at X const (Xr0) spanning Y and s; 'y' = floor/ceiling; 'z' = facing us."""
        if axis == 'x':
            return poly([W(Xr0, Yr0, s0), W(Xr0, Yr0, s1), W(Xr0, Yr1, s1), W(Xr0, Yr1, s0)])
        if axis == 'y':
            return poly([W(Xr0, Yr0, s0), W(Xr1, Yr0, s0), W(Xr1, Yr0, s1), W(Xr0, Yr0, s1)])
        return poly([W(Xr0, Yr0, s0), W(Xr1, Yr0, s0), W(Xr1, Yr1, s0), W(Xr0, Yr1, s0)])
    S = 3.5
    # ceiling, walls, floor
    cv.fill(vgrad('#cfc3ae', '#e6dccb', 0.0, 0.10))
    lw = quad(-1, -1, 1, 0, 1, S, 'x')
    rw = quad(1, -1, 1, 0, 1, S, 'x')
    flm = quad(-1, 1, 1, 1, 1, S, 'y')
    bw = quad(-1, -1, 1, 1, 1, 1, 'z')
    cv.over(hgrad('#d8ccb6', '#efe6d6', XMIN, 0.08), lw)
    cv.over(hgrad('#d6c8b0', '#b8a88e', 0.92, XMAX), rw)
    fn = noise(rng, 30, 2)
    fcol = vgrad('#9a6a3e', '#6a4424', 0.58, 1.0) * (0.9 + 0.2 * fn[..., None])
    cv.over(np.clip(fcol, 0, 1), flm)
    planks = Z()
    for Xr in np.linspace(-1, 1, 17):
        planks = union(planks, line([W(Xr, 1, 1), W(Xr, 1, S)], 0.002))
    cv.over('#4a2c14', planks * flm * 0.5)
    cv.over('#f0e8da', bw)
    # back wall: the great photograph of the lunar surface, maps either side
    ph = rect(0.25, 0.13, 0.75, 0.45)
    cv.shape(rect(0.235, 0.115, 0.765, 0.465), '#2a2420', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.6)
    phz = 0.24
    cv.over('#060608', ph)
    gm = ph * band(phz, 1.0)
    g = vgrad('#7a7874', '#c4c2bc', phz, 0.45) * (0.85 + 0.3 * noise(rng, 40, 3)[..., None])
    cv.over(np.clip(g, 0, 1), gm)
    for (x, y, r) in ((0.33, 0.30, 0.05), (0.58, 0.36, 0.08), (0.68, 0.27, 0.03), (0.45, 0.41, 0.04), (0.40, 0.27, 0.02)):
        cm = ell(x, y, r, r * 0.3) * ph
        cv.mul(cm, 0.4)
        cv.add('#ffffff', np.clip(shift(cm, 0.004, 0.006) - cm, 0, 1) * ph * 0.5)
    cv.shape(ell(0.30, 0.42, 0.035, 0.018) * ph, '#a8a69e', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.4)
    for (x, s0) in ((0.15, 1.0), (0.85, 1.0)):
        cv.shape(rect(x - 0.06, 0.20, x + 0.06, 0.38), '#5a3e24', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.6)
        cv.over('#f2ecdc', rect(x - 0.05, 0.21, x + 0.05, 0.37))
        mf = rock_field(cv, x, 0.29, 0.045, '#a8a6a0', mare=0.5, ncr=4)
        cv.over(mf, ell(x, 0.29, 0.045))
        cv.over('#6a6862', np.clip(ell(x, 0.29, 0.047) - ell(x, 0.29, 0.043), 0, 1) * 0.8)
    # left wall: tall windows and the sunlight they let in
    wins = [(1.12, 1.40), (1.62, 2.05)]
    for (s0, s1) in wins:
        wm = quad(-1, -0.80, s0, 0, 0.50, s1, 'x')
        cv.shape(wm, '#5a3e24', bevel=0, gloss=0, shadow=0, outline=0.5, ow=0.003)
        inner = quad(-1, -0.74, s0 + 0.03, 0, 0.44, s1 - 0.03, 'x')
        cv.over(vgrad('#f4fbff', '#cfe8f4', 0.0, 0.7), inner)
        mull = union(line([W(-1, -0.15, s0), W(-1, -0.15, s1)], 0.004), line([W(-1, -0.8, (s0 + s1) / 2), W(-1, 0.5, (s0 + s1) / 2)], 0.004))
        cv.over('#5a3e24', mull * inner * 0.9)
        # shafts of sunlight and their pools on the floor
        k = 0.9
        pool = poly([W(-1 + (1 - 0.44) * k, 1, s0 + 0.15), W(-1 + (1 - 0.44) * k, 1, s1 + 0.15), W(-1 + (1 + 0.74) * k, 1, s1 + 0.15),
                     W(-1 + (1 + 0.74) * k, 1, s0 + 0.15)], soft=3.0)
        cv.add('#ffe6b0', pool * 0.45)
        shaft = poly([W(-1, -0.74, s0), W(-1, -0.74, s1), W(-1 + (1 + 0.74) * k, 1, s1 + 0.15), W(-1 + (1 + 0.74) * k, 1, s0 + 0.15)],
                     soft=6.0)
        cv.add('#fff2d0', blur(shaft, 0.02) * 0.10)
    # right wall: sample cabinets of many small drawers
    cab = quad(1, -0.30, 1.0, 0, 1.0, 2.6, 'x')
    cv.shape(cab, hgrad('#a8743e', '#7a4e26', 0.92, XMAX), bevel=0, gloss=0, shadow=0, outline=0.6, ow=0.003)
    dr = Z()
    for Yr in np.linspace(-0.30, 1.0, 9):
        dr = union(dr, line([W(1, Yr, 1.0), W(1, Yr, 2.6)], 0.003))
    for s in np.linspace(1.0, 2.6, 12):
        dr = union(dr, line([W(1, -0.30, s), W(1, 1.0, s)], 0.003))
    cv.over('#3e2410', dr * cab * 0.7)
    kl = []
    for Yr in np.linspace(-0.30, 1.0, 9)[:-1] + 0.08:
        for s in np.linspace(1.0, 2.6, 12)[:-1] + 0.065:
            x, y = W(1, Yr, s)
            kl.append((x, y, 0.0035 * s, 0.003 * s))
    knobs = ells(kl)
    cv.add('#ffd890', knobs * cab * 0.7)
    cv.shape(quad(1, -0.36, 1.0, 0, -0.30, 2.6, 'x'), '#5a3a1c', bevel=0, gloss=0, shadow=0, outline=0.4, ow=0.003)
    cv.shape(rect(0.98, 0.07, 1.10, 0.20), '#5a3e24', bevel=0.003, shadow=0.2, outline=0.5)
    cv.over('#f2ecdc', rect(0.99, 0.08, 1.09, 0.19))
    mf = rock_field(cv, 1.04, 0.135, 0.04, '#a8a6a0', mare=0.5, ncr=3)
    cv.over(mf, ell(1.04, 0.135, 0.04))
    # a scientist at the back, behind the case
    person(cv, 0.565, 0.80, 0.30, d=-1, shirt='#f2f2ee', pants='#4a4e56', skin='#a87454', hair='#2a2420', arm=(60, 20), arm2=10,
           lean=0.55, sh=0.2)
    # the table and its glass case with the Moon rock
    cv.mul(blur(ell(0.5, 0.95, 0.22, 0.03), 0.01), 0.45)
    cv.shape(flines([[(0.36, 0.77), (0.35, 0.95)], [(0.64, 0.77), (0.65, 0.95)], [(0.40, 0.77), (0.41, 0.90)], [(0.60, 0.77), (0.59, 0.90)]],
                    0.016), '#6a4424', bevel=0.005, gloss=0.3, shadow=0, outline=0.6)
    cv.shape(rect(0.33, 0.745, 0.67, 0.78), vgrad('#b07a46', '#7a4e28', 0.745, 0.78), bevel=0.008, gloss=0.4, shadow=0.3, outline=0.65)
    case = rect(0.38, 0.60, 0.62, 0.745)
    cv.shape(rect(0.37, 0.722, 0.63, 0.748), '#3a2a1c', bevel=0.004, gloss=0.3, shadow=0, outline=0.6)
    cv.shape(rect(0.44, 0.705, 0.56, 0.724), '#e8e2d4', bevel=0.004, gloss=0.3, shadow=0, outline=0.5)
    lump(cv, 0.50, 0.672, 0.05, col='#7e7c78', light=(-0.6, -0.7), seed=7, rim=0.4)
    cv.over('#d8f0f8', case * 0.16)
    cv.over('#eaf6fa', poly([(0.38, 0.60), (0.42, 0.58), (0.66, 0.58), (0.62, 0.60)]) * 0.35)
    edges = union(line([(0.38, 0.60), (0.38, 0.745)], 0.003), line([(0.62, 0.60), (0.62, 0.745)], 0.003), line([(0.38, 0.60), (0.62, 0.60)], 0.003),
                  line([(0.38, 0.60), (0.42, 0.58), (0.66, 0.58), (0.62, 0.60)], 0.003), line([(0.66, 0.58), (0.66, 0.722)], 0.003))
    cv.add('#ffffff', edges * 0.6)
    cv.add('#ffffff', poly([(0.40, 0.61), (0.43, 0.61), (0.41, 0.74), (0.39, 0.74)]) * 0.3)
    cv.add('#fff4d8', blur(ell(0.50, 0.67, 0.06, 0.04), 0.02) * 0.4)
    # two more bent over the case from either side
    person(cv, 0.255, 0.99, 0.40, d=1, shirt='#f4f4f0', pants='#5a5e66', skin='#e0b896', hair='#8a5a30', arm=(80, 40), arm2=5,
           lean=0.75, sh=0.3)
    person(cv, 0.745, 0.99, 0.41, d=-1, shirt='#eeeeea', pants='#3e4048', skin='#c89a74', hair='#3a2a1c', arm=(75, 35), arm2=5,
           lean=0.7, sh=0.3)


ICONS = {
    'hz_tech_in_situ_resources': hz_tech_in_situ_resources,
    'hz_tech_helium3_mining': hz_tech_helium3_mining,
    'hz_tech_spin_gravity': hz_tech_spin_gravity,
    'hz_tech_space_tethers': hz_tech_space_tethers,
    'hz_tech_comet_harvesting': hz_tech_comet_harvesting,
    'hz_sabatier_propellant_plant': hz_sabatier_propellant_plant,
    'hz_asteroid_bakeout_kilns': hz_asteroid_bakeout_kilns,
    'hz_selenopolis': hz_selenopolis,
    'hz_dilution_cryostat_hall': hz_dilution_cryostat_hall,
    'hz_tranquillity_helium_works': hz_tranquillity_helium_works,
    'hz_despun_docking_hub': hz_despun_docking_hub,
    'hz_spin_nursery': hz_spin_nursery,
    'hz_lunar_and_planetary_institute': hz_lunar_and_planetary_institute,
    'hz_tether_momentum_bank': hz_tether_momentum_bank,
    'hz_tether_ropewalk': hz_tether_ropewalk,
    'hz_cometary_nitrogen_still': hz_cometary_nitrogen_still,
    'hz_whipple_ice_harbor': hz_whipple_ice_harbor,
}

SPLASH = ['hz_selenopolis', 'hz_tranquillity_helium_works', 'hz_lunar_and_planetary_institute', 'hz_whipple_ice_harbor']

if __name__ == '__main__':
    from sheet import run
    keys = None
    if MODE == 'splash' and len(sys.argv) <= 1:
        keys = SPLASH
    run('icons_r7_to', 'r7_to', keys=keys, procs=int(os.environ.get('TO_PROCS', '3')))
