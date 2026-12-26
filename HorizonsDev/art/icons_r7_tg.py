"""Horizons round 7 "Tapestry", batch TG - the thread "the Forge" (fire, metal, materials): painter TG.

8 technology emblems (fin(cv, 'azure'), no badge), 10 ordinary buildings, 4 World Wonders and 1 National Wonder
(icon + splash from ONE scene function). From the charcoal clamp to programmable matter: turf and smoke, turquoise
glaze, tapped iron, grey coke, black rubber, white alumina, lilac rare earths and silver catoms.

    python icons_r7_tg.py [ids]                      -> 64 px icons
    PAINT_MODE=splash python icons_r7_tg.py [ids]    -> 720 x 480 wonder splashes
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, fig, bez, glowdot
from icons_r6_outbound import human
import kit_people as KP
import kit_scenery as KS

ICON = (MODE == 'icon')


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def field(cv, top, bottom, hot=None, cx=0.5, cy=0.45, r=0.8, k=0.5):
    """Plain graded backdrop for the emblems after the Industrial era: vertical gradient + a soft glow."""
    cv.fill(vgrad(top, bottom, 0.0, 1.0))
    if hot:
        d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r
        cv.add(hot, np.clip(1 - d, 0, 1) ** 1.6 * k)
    n = noise(cv.rng, 6, 3)
    cv.img = np.clip(cv.img * (0.94 + 0.12 * n[..., None]), 0, 1)


def cylf(col, cx, cy, r, ang=90.0, spec=0.3, amb=0.42):
    """Colour field of a cylinder whose axis points at screen angle ang (90 = upright), radius r, lit from the left."""
    a = math.radians(ang)
    nx, ny = math.sin(a), math.cos(a)
    t = np.clip(((XN - cx) * nx + (YN - cy) * ny) / max(r, 1e-4), -1, 1)
    lam = np.clip(np.cos((t + 0.3) * 1.25), 0, 1)
    shade = amb + (1 - amb) * lam
    out = C(col) * shade[..., None]
    out = out + spec * (np.clip(1 - np.abs(t + 0.45) / 0.14, 0, 1) ** 2)[..., None]
    return np.clip(out, 0, 1)


def coursework(cv, m, x0, x1, y0, y1, dy, bw, k=0.28, lw=None):
    """Mortar courses with staggered joints (brick or ashlar), darkening inside mask m."""
    lw = lw or mw(0.008, 0.0026)
    rs = []
    for i, y in enumerate(np.arange(y0, y1, dy)):
        rs.append((x0, y, x1, y + lw))
        off = (bw / 2) * (i % 2)
        for x in np.arange(x0 - off, x1, bw):
            rs.append((x, y, x + lw, y + dy))
    cv.mul(rects(rs) * m, k)


def mirror(arr, y):
    """Mirror a mask (or image) about the horizontal line at normalised y; rows with no source become 0."""
    r0 = y * (U - 1)
    src = np.round(2 * r0 - np.arange(H)).astype(int)
    ok = ((src >= 0) & (src < H)).astype(np.float32)
    out = arr[np.clip(src, 0, H - 1)]
    return out * ok.reshape((H,) + (1,) * (arr.ndim - 1))


def balls(cv, pts, col, gloss=0.7, shadow=0.25, outline=0.45, glowc=None, gk=0.5):
    """Many small lit spheres [(x, y, r), ...] in one pass (they must not touch)."""
    if not pts:
        return Z()
    m = ells([(x, y, r, r) for (x, y, r) in pts])
    rm = max(p[2] for p in pts)
    if glowc:
        cv.glow(m, glowc, rm * 2.5, gk)
    cv.shape(m, col, bevel=rm * 0.95, depth=1.6, gloss=gloss, shadow=shadow, outline=outline, ow=mw(0.006, 0.0025),
             sh_off=(rm * 0.35, rm * 0.5), sh_blur=rm * 0.5, grad=0)
    return m


def sparks(cv, x, y, n, a0, a1, l0, l1, col='#ffc860', w=None, spread=0.02):
    """Short glowing streaks flying out of (x, y) at screen angles a0..a1 (degrees, -90 = up)."""
    rng = cv.rng
    w = w or mw(0.010, 0.0035)
    segs = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * rng.random())
        L = l0 + (l1 - l0) * rng.random()
        d0 = spread + 0.03 * rng.random()
        p0 = (x + math.cos(a) * d0, y + math.sin(a) * d0)
        p1 = (p0[0] + math.cos(a) * L, p0[1] + math.sin(a) * L)
        segs.append((p0, p1))
    m = lines(segs, w)
    cv.glow(m, col, w * 3, 0.8)
    cv.add(lighten(col, 0.6), m)


def wisp(cv, p0, p1, p2, w, col='#8a8680', a=0.6):
    """A soft curling thread of smoke along a quadratic curve, fading upward."""
    m = blur(line(bez(p0, p1, p2), w), w * 0.45)
    fade = np.clip((YN - p2[1]) / max(1e-3, p0[1] - p2[1]), 0.15, 1.0)
    cv.over(col, np.clip(m * 1.5, 0, 1) * fade * a)


def molten(cv, m, glow=0.04, k=1.0):
    """Glowing liquid metal in mask m."""
    cv.glow(m, '#ff6a14', glow, 0.9 * k)
    cv.shape(m, '#ff9a2a', bevel=mw(0.012, 0.006), gloss=0.5, shadow=0, outline=0.35, grad=0, ow=mw(0.008, 0.003))
    core = np.clip((blur(m, mw(0.006, 0.003)) - 0.6) * 3, 0, 1)
    cv.add('#fff2b0', core * 0.95)


def taper(p0, p1, w0, w1):
    """Quadrilateral from p0 (half-width w0) to p1 (half-width w1)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    return poly([(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1),
                 (p1[0] - nx * w1, p1[1] - ny * w1), (p0[0] - nx * w0, p0[1] - ny * w0)])


def lump_mask(cx, cy, r, rng, n=13, jit=0.25, kx=1.0, ky=1.0, soft=1.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + 0.3
        rr = r * (1 - jit + jit * 1.6 * rng.random())
        pts.append((cx + rr * math.cos(a) * kx, cy + rr * math.sin(a) * ky))
    return poly(pts, soft=soft)


def crys_mask(x, y, L, w, ang):
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    full = poly([(x + nx * w, y + ny * w), (x + ux * L * 0.72 + nx * w, y + uy * L * 0.72 + ny * w), (x + ux * L, y + uy * L),
                 (x + ux * L * 0.72 - nx * w, y + uy * L * 0.72 - ny * w), (x - nx * w, y - ny * w)])
    half = poly([(x, y), (x + ux * L * 0.72, y + uy * L * 0.72), (x + ux * L, y + uy * L),
                 (x + ux * L * 0.72 + nx * w, y + uy * L * 0.72 + ny * w), (x + nx * w, y + ny * w)])
    return full, half


def crystal(cv, x, y, L, w, ang, col):
    full, half = crys_mask(x, y, L, w, ang)
    cv.shape(full, col, bevel=w * 0.6, depth=1.4, gloss=0.8, shadow=0.25, outline=0.5, grad=0)
    cv.add('#ffffff', half * 0.22)


def person(cv, cx, base, s, d=1, body='#3a4a6a', skin='#c89a74', hair='#1e1612', arm=0, arm2=0, stride=0.12,
           robe=None, hat=None, hatcol='#18181c', legs=None, lean=0.0, rim=None):
    """human() from the outbound module plus a long robe and a few period hats."""
    m, hand, (hx, hy), hr = human(cv, cx, base, s, d, body, skin, hair, arm, arm2, stride, lean=lean, legs=legs, sh=0.2,
                                  rim=rim)
    ow = mw(0.006, 0.0022)
    if robe:
        rm = poly([(cx - s * 0.13, base - s * 0.75), (cx + s * 0.13, base - s * 0.75), (cx + s * 0.21, base - s * 0.02),
                   (cx - s * 0.21, base - s * 0.02)])
        cv.shape(rm, robe, bevel=max(0.002, s * 0.03), shadow=0.15, outline=0.5, gloss=0.1, ow=ow)
        cv.shape(rect(cx - s * 0.12, base - s * 0.52, cx + s * 0.12, base - s * 0.48), darken(robe, 0.35), bevel=0,
                 shadow=0, outline=0.2, ow=ow)
    if hat == 'futou':
        cap = rrect(hx - hr * 0.95, hy - hr * 1.6, hx + hr * 0.95, hy - hr * 0.3, hr * 0.4)
        wings = rect(hx - hr * 2.9, hy - hr * 1.05, hx + hr * 2.9, hy - hr * 0.8)
        cv.shape(union(cap, wings), hatcol, bevel=0.002, shadow=0, outline=0.4, ow=ow)
    elif hat == 'tricorn':
        cv.shape(poly([(hx - hr * 1.7, hy - hr * 0.45), (hx - hr * 0.7, hy - hr * 1.55), (hx + hr * 0.7, hy - hr * 1.55),
                       (hx + hr * 1.7, hy - hr * 0.45), (hx, hy - hr * 0.85)]), hatcol, bevel=0.002, shadow=0,
                 outline=0.4, ow=ow)
    elif hat == 'schacht':
        cv.shape(union(rect(hx - hr * 0.85, hy - hr * 2.5, hx + hr * 0.85, hy - hr * 0.4),
                       rect(hx - hr * 1.15, hy - hr * 0.65, hx + hr * 1.15, hy - hr * 0.4)), hatcol, bevel=0.002, shadow=0,
                 outline=0.4, ow=ow)
        cv.shape(ell(hx + d * hr * 0.2, hy - hr * 1.5, hr * 0.32), '#e8b840', bevel=0.001, shadow=0, outline=0.2, ow=ow)
    elif hat == 'wig' and d:
        KP.wear(cv, 'wig', hx, hy, hr, d, '#eceae4', 0.4)
    elif hat == 'wig':
        cv.shape(union(ell(hx - d * hr * 0.25, hy - hr * 0.45, hr * 1.0, hr * 0.7),
                       ell(hx - d * hr * 0.75, hy + hr * 0.2, hr * 0.45, hr * 0.6)), '#eceae4', bevel=0.002, shadow=0,
                 outline=0.35, ow=ow)
    elif hat == 'bun':
        cv.shape(ell(hx - d * hr * 0.35, hy - hr * 1.05, hr * 0.5), hair, bevel=0.002, shadow=0, outline=0.35, ow=ow)
    return m, hand, (hx, hy), hr


# ---------------------------------------------------------------- blue-and-white porcelain
MEIPING = [(0.00, 0.050), (0.035, 0.056), (0.06, 0.046), (0.09, 0.075), (0.13, 0.15), (0.19, 0.195), (0.27, 0.215),
           (0.38, 0.21), (0.55, 0.175), (0.75, 0.13), (0.92, 0.105), (0.97, 0.112), (1.0, 0.112)]


def vase(cv, cx, base, h, wk=1.0, decor=1.0):
    """Ming meiping vase in cobalt blue on white: neck band, shoulder lappets, a dragon, lotus panels round the foot.
    decor < 1 leaves the vase unfinished (for the painter at work)."""
    top = base - h
    R = [(cx + w * h * wk, top + t * h) for (t, w) in MEIPING]
    L = [(cx - w * h * wk, top + t * h) for (t, w) in MEIPING[::-1]]
    m = poly(R + L)
    wmax = 0.215 * h * wk
    cv.shape(m, '#f4f6f8', bevel=wmax * 0.55, depth=1.0, gloss=0.55, shadow=0.35, outline=0.6, grad=0.05,
             ow=mw(0.009, 0.003))
    cob = '#1f3d9c'
    lw = mw(0.016, h * 0.022)
    deco = union(rect(cx - h, top + 0.06 * h, cx + h, top + 0.085 * h),
                 rect(cx - h, top + 0.135 * h, cx + h, top + 0.155 * h))
    lap = []
    for i in range(-4, 5):
        x = cx + i * 0.075 * h * wk
        lap.append([(x - 0.03 * h * wk, top + 0.15 * h), (x + 0.03 * h * wk, top + 0.15 * h), (x, top + 0.215 * h)])
    deco = union(deco, polys(lap))
    if decor >= 0.5:
        deco = union(deco, rect(cx - h, top + 0.915 * h, cx + h, top + 0.95 * h))
        pan = []
        for i in range(-4, 5):
            x = cx + i * 0.055 * h * wk
            pan.append(((x, top + 0.90 * h), (x, top + 0.80 * h)))
        deco = union(deco, lines(pan, lw * 0.7), rect(cx - h, top + 0.775 * h, cx + h, top + 0.79 * h))
    if decor >= 1.0:
        # the dragon: a sinuous body with a head, three clawed legs and a few cloud scrolls
        s1 = bez((cx - 0.15 * h * wk, top + 0.44 * h), (cx - 0.07 * h * wk, top + 0.25 * h), (cx + 0.01 * h * wk, top + 0.42 * h))
        s2 = bez((cx + 0.01 * h * wk, top + 0.42 * h), (cx + 0.08 * h * wk, top + 0.62 * h), (cx + 0.17 * h * wk, top + 0.36 * h))
        body = line(s1 + s2[1:], lw * 1.25)
        hx, hy = cx - 0.15 * h * wk, top + 0.45 * h
        head = union(ell(hx, hy, 0.03 * h * wk, 0.025 * h), ell(hx - 0.03 * h * wk, hy + 0.01 * h, 0.025 * h * wk, 0.012 * h),
                     line([(hx + 0.005 * h, hy - 0.02 * h), (hx + 0.04 * h * wk, hy - 0.06 * h)], lw * 0.5))
        claws = lines([((cx - 0.06 * h * wk, top + 0.32 * h), (cx - 0.09 * h * wk, top + 0.27 * h)),
                       ((cx + 0.05 * h * wk, top + 0.52 * h), (cx + 0.03 * h * wk, top + 0.59 * h)),
                       ((cx + 0.13 * h * wk, top + 0.45 * h), (cx + 0.18 * h * wk, top + 0.50 * h))], lw * 0.6)
        clouds = union(ring(cx + 0.10 * h * wk, top + 0.29 * h, 0.022 * h, 0.016 * h, lw * 0.45),
                       ring(cx - 0.10 * h * wk, top + 0.60 * h, 0.022 * h, 0.016 * h, lw * 0.45))
        deco = union(deco, body, head, claws, clouds)
    elif decor > 0:
        s1 = bez((cx - 0.15 * h * wk, top + 0.44 * h), (cx - 0.07 * h * wk, top + 0.25 * h), (cx + 0.01 * h * wk, top + 0.42 * h))
        deco = union(deco, line(s1, lw * 1.25))
    cv.over(cob, deco * m * 0.93)
    cv.mul(m * np.clip((XN - cx + wmax * 0.1) / wmax, 0, 1) ** 1.6, 0.35)
    cv.add('#ffffff', ell(cx - wmax * 0.5, top + 0.33 * h, wmax * 0.11, h * 0.11, soft=2.5) * m * 0.7)
    return m


# ---------------------------------------------------------------- an open pit
def pit(cv, cx, cy, rx, ry, n, drop, bench='#cfa262', wall='#8e4c2c', deep='#4a2c1e', water='#7d998a', bw=0.024):
    """Terraced open pit seen obliquely: each level a bench ring (light) and a wall (rust), smaller and lower."""
    tex = noise(cv.rng, 34, 3)
    ph = cv.rng.random(4) * 2 * math.pi

    def wob(th, t):
        return (1 + 0.07 * math.sin(2 * th + ph[0] + t * 1.5) + 0.045 * math.sin(3 * th + ph[1] - t * 2.0)
                + 0.025 * math.sin(5 * th + ph[2] + t * 3.0))

    def blob(x, y, a, b, t):
        pts = []
        for j in range(90):
            th = 2 * math.pi * j / 90
            w = wob(th, t)
            pts.append((x + a * w * math.cos(th), y + b * w * math.sin(th)))
        return poly(pts)
    for i in range(n):
        t = i / float(n)
        k = 1 - 0.78 * t
        y = cy + drop * t
        E = blob(cx, y, rx * k, ry * k, t)
        bc = C(mix(bench, deep, t * 0.55)) * (0.86 + 0.28 * tex[..., None])
        cv.over(np.clip(bc, 0, 1), E)
        cv.add('#fff0c8', np.clip(E - shift(E, 0, mw(0.006, 0.003)), 0, 1) * 0.35)
        bb = bw * (1 - t * 0.4)
        W = blob(cx, y + 0.003, rx * k - bb, ry * k - bb * ry / rx, t)
        wc = C(mix(wall, deep, t * 0.8)) * (0.78 + 0.4 * tex[..., None])
        # rock strata on the walls
        st = 0.9 + 0.2 * np.sin((YN - y) * 260 + tex * 6)
        cv.over(np.clip(wc * st[..., None], 0, 1), W)
    kk = (1 - 0.78) * 0.85
    Wm = blob(cx, cy + drop * (n - 0.6) / n, rx * kk, ry * kk, 1.0)
    cv.shape(Wm, vgrad(lighten(water, 0.15), darken(water, 0.2), cy + drop - ry * kk, cy + drop + ry * kk), bevel=0.006,
             depth=-0.8, gloss=0.3, shadow=0, outline=0.3, ow=mw(0.006, 0.002))

    def at(lev, deg):
        t = lev / float(n)
        th = math.radians(deg)
        k = (1 - 0.78 * t) * wob(th, t)
        return (cx + rx * k * math.cos(th), cy + drop * t + ry * k * math.sin(th))
    return at


def haul_truck(cv, x, base, s, d=1, col='#e4b42c'):
    """A giant mining dump truck seen from the side: huge tyres, a dump body whose canopy shields the cab."""
    P = lambda u, v: (x + d * u * s, base - v * s)
    ow = mw(0.008, 0.0025)
    cv.mul(blur(ell(x + d * 0.02 * s, base + 0.01 * s, 0.55 * s, 0.05 * s), 0.01), 0.5)
    cv.shape(poly([P(-0.44, 0.20), P(0.46, 0.20), P(0.46, 0.34), P(-0.44, 0.34)]), '#3a3a3e', bevel=0.004, shadow=0.2,
             outline=0.5, ow=ow)
    dump = poly([P(-0.52, 0.34), P(0.26, 0.34), P(0.30, 0.56), P(0.50, 0.60), P(0.50, 0.66), P(-0.30, 0.66), P(-0.56, 0.56)])
    cv.shape(dump, col, bevel=mw(0.012, 0.004), gloss=0.35, shadow=0.25, outline=0.6, ow=ow)
    cv.mul(lines([(P(-0.30, 0.38), P(-0.30, 0.64)), (P(-0.05, 0.36), P(-0.05, 0.64)), (P(0.18, 0.36), P(0.18, 0.62))],
                 mw(0.008, 0.002)) * dump, 0.35)
    cab = poly([P(0.28, 0.34), P(0.46, 0.34), P(0.46, 0.56), P(0.30, 0.56)])
    cv.shape(cab, col, bevel=mw(0.008, 0.003), gloss=0.3, shadow=0, outline=0.6, ow=ow)
    cv.shape(poly([P(0.33, 0.42), P(0.44, 0.42), P(0.44, 0.53), P(0.33, 0.53)]), '#2a3a48', bevel=0, shadow=0,
             outline=0.3, ow=ow)
    for u in (-0.30, 0.30):
        wx, wy = P(u, 0.19)
        cv.shape(ell(wx, wy, 0.19 * s), '#1e1e22', bevel=0.06 * s, gloss=0.25, shadow=0.2, outline=0.6, ow=ow)
        cv.shape(ell(wx, wy, 0.08 * s), '#b89a3a', bevel=0.02 * s, gloss=0.4, shadow=0, outline=0.4, ow=ow)


# ============================================================== 1. Charcoal Burning (tech, Ancient)
def hz_tech_charcoal_burning():
    cv = Canvas(72701)
    rng = cv.rng
    K.parchment(cv, '#dcc496')
    cx, base, rx, ry = 0.50, 0.80, 0.38, 0.42
    wisp(cv, (0.50, 0.42), (0.38, 0.28), (0.54, 0.08), 0.065, '#55504a', 0.85)
    wisp(cv, (0.32, 0.54), (0.18, 0.42), (0.26, 0.22), 0.05, '#615b54', 0.75)
    wisp(cv, (0.69, 0.52), (0.84, 0.40), (0.76, 0.20), 0.05, '#615b54', 0.75)
    cv.shape(rect(0.07, base - 0.01, 0.93, 0.88), vgrad('#5e4429', '#3a2a1a', base, 0.88), bevel=0.012, shadow=0.2)
    dome = ell(cx, base, rx, ry) * band(-1, base + 0.003)
    n = noise(rng, 9, 3)
    turf = np.clip((n - 0.5) * 4, 0, 1)[..., None] * 0.65
    col = C('#7a5434') * (1 - turf) + C('#6a6a36') * turf
    col = col * (0.88 + 0.24 * noise(rng, 30, 2)[..., None])
    cv.shape(dome, np.clip(col, 0, 1), bevel=0.16, depth=1.1, gloss=0.08, shadow=0.35)
    sods = Z()
    for k in (0.40, 0.60, 0.80):
        sods = union(sods, ring(cx, base, rx * k, ry * k, 0.012))
    cv.mul(sods * dome, 0.35)
    for (vx, vy) in ((0.30, 0.66), (0.71, 0.62), (0.56, 0.50)):
        glowdot(cv, vx, vy, 0.013, '#ff5a1a', g=3.0, strength=0.85)
    op = union(rect(0.43, 0.71, 0.57, base), ell(0.50, 0.71, 0.07, 0.065))
    cv.glow(op, '#ff5a10', 0.06, 1.0)
    cv.shape(op, '#3a0c06', bevel=0.02, depth=-1.0, gloss=0, shadow=0, outline=0.6)
    cv.add('#ff6a1c', blur(op * band(0.68, 1), 0.012) * op * 1.2)
    cv.add('#ffd27a', ell(0.50, base - 0.025, 0.045, 0.035, soft=2) * 0.95)
    return fin(cv, 'azure')


# ============================================================== 2. Glazing (tech, Ancient)
def hz_tech_glazing():
    cv = Canvas(72702)
    K.parchment(cv, '#d8c59c')
    cx = 0.5
    prof = [(0.20, 0.155), (0.235, 0.14), (0.27, 0.125), (0.31, 0.15), (0.37, 0.22), (0.45, 0.285), (0.55, 0.315),
            (0.65, 0.305), (0.74, 0.265), (0.81, 0.21), (0.85, 0.175), (0.88, 0.17)]
    body = poly([(cx + w, y) for (y, w) in prof] + [(cx - w, y) for (y, w) in prof[::-1]])
    cv.mul(blur(ell(0.54, 0.885, 0.32, 0.04), 0.02), 0.5)
    cv.shape(body, '#efe2c4', bevel=0.16, depth=1.1, gloss=0.25, shadow=0.0, outline=0.6)
    drips = [(0.255, 0.68, 0.055), (0.345, 0.78, 0.05), (0.435, 0.70, 0.055), (0.53, 0.80, 0.055), (0.62, 0.72, 0.05),
             (0.71, 0.75, 0.045)]
    gm = band(-1, 0.60)
    for (x, yb, w) in drips:
        gm = union(gm, rect(x - w / 2, 0.55, x + w / 2, yb - w / 2), ell(x, yb - w / 2, w * 0.58, w * 0.62))
    gm = gm * body
    cv.shape(gm, vgrad('#52e0d6', '#0f8c8a', 0.2, 0.8), bevel=0.028, depth=1.2, gloss=0.6, shadow=0.3, outline=0.35,
             sh_off=(0.004, 0.009), sh_blur=0.008, grad=0)
    cv.mul(body * np.clip((XN - cx + 0.05) / 0.32, 0, 1) ** 1.6, 0.45)
    cv.shape(ell(cx, 0.205, 0.158, 0.038), '#2ec4bc', bevel=0.012, gloss=0.5, shadow=0, outline=0.5)
    cv.shape(ell(cx, 0.207, 0.122, 0.024), '#0b4846', bevel=0.008, depth=-1, gloss=0, shadow=0, outline=0.4)
    cv.add('#ffffff', ell(0.385, 0.43, 0.045, 0.085, soft=2.5) * 0.9)
    cv.add('#ffffff', ell(0.345, 0.60, 0.018, 0.035, soft=2) * 0.5)
    return fin(cv, 'azure')


# ============================================================== 3. Blast Furnace (tech, Medieval)
def hz_tech_blast_furnace():
    cv = Canvas(72703)
    rng = cv.rng
    K.parchment(cv, '#d2b98c')
    bed = rect(0.04, 0.76, 0.96, 0.93)
    sandc = C('#c9a368') * (0.86 + 0.26 * noise(rng, 30, 2))[..., None]
    cv.shape(bed, np.clip(sandc, 0, 1), bevel=0.012, gloss=0.05, shadow=0.2)
    fm = poly([(0.07, 0.80), (0.15, 0.13), (0.41, 0.13), (0.50, 0.80)])
    cv.shape(fm, hgrad('#6e6c6a', '#363432', 0.07, 0.5), bevel=0.02, gloss=0.1)
    coursework(cv, fm, 0.04, 0.52, 0.15, 0.80, 0.075, 0.11, k=0.4, lw=0.010)
    cv.glow(rect(0.18, 0.06, 0.38, 0.11), '#ff7a1a', 0.045, 0.85)
    cv.shape(rect(0.13, 0.10, 0.43, 0.15), '#2e2c2a', bevel=0.012)
    tap = union(rect(0.355, 0.60, 0.475, 0.75), ell(0.415, 0.60, 0.06, 0.05))
    cv.shape(tap, '#1a0e0a', bevel=0.015, depth=-1.0, gloss=0, shadow=0, outline=0.6)
    cv.add('#ff7a20', blur(tap, 0.02) * tap * 0.9)
    groove = union(line([(0.585, 0.805), (0.93, 0.805)], 0.05),
                   lines([((x, 0.805), (x - 0.025, 0.895)) for x in (0.69, 0.79, 0.89)], 0.034))
    cv.mul(blur(groove, 0.01), 0.55)
    molten(cv, groove * np.clip((blur(groove, 0.004) - 0.2) * 2, 0, 1), 0.035)
    stream = line(bez((0.44, 0.665), (0.57, 0.63), (0.605, 0.80)), 0.055)
    molten(cv, stream, 0.05)
    sparks(cv, 0.60, 0.76, 10, -165, -20, 0.03, 0.08, spread=0.02)
    return fin(cv, 'azure')


# ============================================================== 4. Coke Smelting (tech, Renaissance)
def hz_tech_coke_smelting():
    cv = Canvas(72704)
    rng = cv.rng
    K.parchment(cv, '#cbae80')
    cv.glow(ell(0.5, 0.80, 0.36, 0.08), '#ff4a10', 0.06, 0.9)
    m = lump_mask(0.50, 0.50, 0.32, rng, n=14, jit=0.22, kx=1.06, ky=0.86)
    small = [lump_mask(0.19, 0.80, 0.075, rng, n=9, jit=0.3), lump_mask(0.82, 0.79, 0.085, rng, n=9, jit=0.3)]
    cv.glow(m * band(0.48, 1.0), '#ff3a0a', 0.06, 0.9)
    for sm in small:
        cv.glow(sm, '#ff3a0a', 0.03, 0.8)
    for mm in [m] + small:
        n = noise(rng, 26, 3)
        col = C('#8e9096') * (0.76 + 0.42 * n[..., None])
        cv.shape(mm, np.clip(col, 0, 1), bevel=0.06 if mm is m else 0.025, depth=1.3, gloss=0.5, shadow=0.35)
        inner = np.clip((blur(mm, 0.01) - 0.55) * 3, 0, 1)
        pores = np.clip((noise(rng, 48, 2) - 0.57) * 7, 0, 1) * inner
        cv.mul(pores, 0.85)
        cv.add('#e2e6ec', np.clip(shift(pores, 0.004, 0.006) - pores, 0, 1) * 0.35)
        d = ndi.distance_transform_edt(mm > 0.5) / U
        low = np.clip((YN - 0.42) / 0.30, 0, 1)
        cv.add('#ff4012', np.clip(1 - d / 0.06, 0, 1) * mm * low * 0.95)
        cv.add('#ffb050', np.clip(1 - d / 0.02, 0, 1) * mm * np.clip((YN - 0.56) / 0.2, 0, 1) * 0.8)
    return fin(cv, 'azure')


# ============================================================== 5. Vulcanization (tech, Industrial)
def hz_tech_vulcanization():
    cv = Canvas(72705)
    field(cv, '#efe2b2', '#a48c58', hot='#fff8dc', cy=0.42, k=0.4)
    cx, cy, R, r = 0.44, 0.47, 0.34, 0.14
    cv.mul(blur(ell(cx + 0.04, 0.86, 0.30, 0.045), 0.02), 0.5)
    tyre = sub(ell(cx, cy, R, R), ell(cx, cy, r, r))
    cv.shape(tyre, '#2a2a2e', bevel=0.10, depth=1.3, gloss=0.55, shadow=0.35)
    tr = []
    for i in range(30):
        a = 2 * math.pi * i / 30
        tr.append(((cx + (R - 0.06) * math.cos(a), cy + (R - 0.06) * math.sin(a)),
                   (cx + (R + 0.01) * math.cos(a), cy + (R + 0.01) * math.sin(a))))
    cv.mul(lines(tr, 0.017) * tyre, 0.8)
    cv.add('#ffffff', ring(cx, cy, r + 0.05, r + 0.05, 0.008) * 0.12)
    sx, sb = 0.81, 0.865
    heap = ell(sx, sb, 0.10, 0.05) * band(-1, sb)
    K.flame(cv, sx, sb - 0.025, 0.20)
    cv.shape(heap, '#f2d21e', bevel=0.02, gloss=0.4, shadow=0.3)
    cv.add('#fff8c0', ell(sx - 0.03, sb - 0.03, 0.02, 0.01, soft=1.5) * 0.6)
    return fin(cv, 'azure')


# ============================================================== 6. Aluminum Smelting (tech, Industrial)
def hz_tech_aluminum_smelting():
    cv = Canvas(72706)
    field(cv, '#14264e', '#060b1a', hot='#2e64c0', cy=0.40, k=0.55)
    BFL, BFR, TFR, TFL = (0.13, 0.84), (0.74, 0.84), (0.67, 0.68), (0.21, 0.68)
    TBL, TBR, BBR = (0.29, 0.58), (0.76, 0.58), (0.85, 0.74)
    cv.mul(blur(ell(0.50, 0.85, 0.42, 0.04), 0.02), 0.5)
    side = poly([TFR, BFR, BBR, TBR])
    front = poly([BFL, BFR, TFR, TFL])
    top = poly([TFL, TFR, TBR, TBL])
    cv.shape(side, hgrad('#8e9aa8', '#56626e', 0.67, 0.85), bevel=0.008, gloss=0.3, shadow=0.3, outline=0.6, grad=0)
    cv.shape(front, vgrad('#c8d2dc', '#87929e', 0.68, 0.84), bevel=0.008, gloss=0.4, shadow=0, outline=0.6, grad=0)
    cv.shape(top, hgrad('#ffffff', '#c6d0da', 0.21, 0.76), bevel=0.008, gloss=0.6, shadow=0, outline=0.6, grad=0)
    cv.add('#ffffff', poly([(0.33, 0.60), (0.45, 0.60), (0.37, 0.665), (0.26, 0.665)], soft=1.5) * 0.5)
    bolt = poly([(0.57, 0.06), (0.35, 0.33), (0.49, 0.33), (0.40, 0.575), (0.68, 0.26), (0.54, 0.26), (0.67, 0.06)])
    cv.glow(bolt, '#4aa8ff', 0.07, 1.0)
    cv.glow(ell(0.42, 0.58, 0.08, 0.03), '#8fd0ff', 0.04, 0.7)
    cv.shape(bolt, '#f4faff', bevel=0.012, gloss=0.5, shadow=0, outline=0.45)
    return fin(cv, 'azure')


# ============================================================== 7. Rare Earth Processing (tech, Information)
def hz_tech_rare_earth_processing():
    cv = Canvas(72707)
    field(cv, '#3a2e4a', '#120e1a', hot='#6a5490', cy=0.50, k=0.5)
    cx, cy, Ro, Ri = 0.5, 0.35, 0.28, 0.115
    arcm = sub(ell(cx, cy, Ro, Ro), ell(cx, cy, Ri, Ri)) * band(-1, cy + 0.002)
    legs = union(rect(cx - Ro, cy - 0.002, cx - Ri, 0.62), rect(cx + Ri, cy - 0.002, cx + Ro, 0.62))
    mag = union(arcm, legs)
    cv.shape(mag, agrad('#f6f8fa', '#7a828e', 35), bevel=0.05, depth=1.2, gloss=0.65, shadow=0.35)
    tips = union(rect(cx - Ro, 0.54, cx - Ri, 0.62), rect(cx + Ri, 0.54, cx + Ro, 0.62))
    cv.shape(tips, '#34363e', bevel=0.02, gloss=0.4, shadow=0, outline=0.5)
    pink, lilac, pale = '#f4a6d0', '#c39ef0', '#e8c8f4'
    for (x, y, L, w, a, col) in [(0.36, 0.63, 0.15, 0.026, 28, pale), (0.64, 0.63, 0.15, 0.026, 152, pale),
                                 (0.27, 0.62, 0.15, 0.03, 122, lilac), (0.35, 0.62, 0.16, 0.03, 80, lilac),
                                 (0.30, 0.62, 0.22, 0.036, 100, pink),
                                 (0.73, 0.62, 0.15, 0.03, 58, pink), (0.65, 0.62, 0.16, 0.03, 102, pink),
                                 (0.70, 0.62, 0.22, 0.036, 82, lilac)]:
        crystal(cv, x, y, L, w, a, col)
    return fin(cv, 'azure')


# ============================================================== 8. Programmable Matter (tech, Transhuman)
def hz_tech_programmable_matter():
    cv = Canvas(72708)
    rng = cv.rng
    field(cv, '#0a0e16', '#020306', hot='#1e3c5e', cy=0.5, k=0.55)
    cx, cy, a = 0.57, 0.52, 0.30
    c30, s30 = 0.866 * a, 0.5 * a
    n, r = 5, 0.0235

    def grid(o, u, v, skip=()):
        out = []
        for i in range(n):
            for j in range(n):
                if (i, j) in skip:
                    continue
                out.append((o[0] + u[0] * (i + 0.5) / n + v[0] * (j + 0.5) / n,
                            o[1] + u[1] * (i + 0.5) / n + v[1] * (j + 0.5) / n, r))
        return out
    hexm = poly([(cx, cy - a), (cx + c30, cy - s30), (cx + c30, cy + s30), (cx, cy + a), (cx - c30, cy + s30), (cx - c30, cy - s30)])
    cv.glow(hexm, '#5ab0ff', 0.09, 0.45)
    ftop = poly([(cx, cy - a), (cx + c30, cy - s30), (cx, cy), (cx - c30, cy - s30)])
    fleft = poly([(cx - c30, cy - s30), (cx, cy), (cx, cy + a), (cx - c30, cy + s30)])
    fright = poly([(cx, cy), (cx + c30, cy - s30), (cx + c30, cy + s30), (cx, cy + a)])
    cv.over('#9fc8ec', ftop * 0.30)
    cv.over('#4a6a8c', fleft * 0.35)
    cv.over('#22344a', fright * 0.45)
    top = grid((cx, cy - a), (c30, s30), (-c30, s30), skip={(0, 0), (1, 0), (0, 1)})
    left = grid((cx - c30, cy - s30), (c30, s30), (0, a))
    right = grid((cx, cy), (c30, -s30), (0, a), skip={(4, 0), (4, 1), (3, 0)})
    balls(cv, left, '#a2aebc', gloss=0.6)
    balls(cv, right, '#5c6878', gloss=0.45)
    balls(cv, top, '#f4f8fc', gloss=0.8, shadow=0.15)
    edges = lines([((cx, cy), (cx, cy + a)), ((cx, cy), (cx - c30, cy - s30)), ((cx, cy), (cx + c30, cy - s30)),
                   ((cx - c30, cy - s30), (cx - c30, cy + s30)), ((cx - c30, cy + s30), (cx, cy + a)),
                   ((cx, cy + a), (cx + c30, cy + s30)), ((cx + c30, cy + s30), (cx + c30, cy - s30)),
                   ((cx - c30, cy - s30), (cx, cy - a)), ((cx, cy - a), (cx + c30, cy - s30))], 0.008)
    cv.glow(edges, '#7fd0ff', 0.012, 0.8)
    cv.add('#c8ecff', edges * 0.55)
    path = bez((0.10, 0.88), (0.10, 0.30), (0.52, 0.17), n=40)
    fly = []
    trails = []
    for k, t in enumerate((0.04, 0.17, 0.30, 0.42, 0.53, 0.63, 0.72, 0.80, 0.87)):
        i = int(t * 40)
        x, y = path[i]
        rr = 0.012 + 0.016 * t
        fly.append((x, y, rr))
        j = max(0, i - 3)
        trails.append(((path[j][0], path[j][1]), (x, y)))
    for (x, y, rr) in ((0.90, 0.24, 0.016), (0.86, 0.13, 0.012), (0.93, 0.36, 0.011)):
        fly.append((x, y, rr))
        trails.append(((x + 0.04, y - 0.03), (x, y)))
    cv.add('#7fc8ff', blur(lines(trails, 0.012), 0.006) * 0.5)
    balls(cv, fly, '#dfe8f2', gloss=0.8, shadow=0, glowc='#8fd0ff', gk=0.6)
    return fin(cv, 'azure')


# ============================================================== 9. Coppice Wood (Ancient building)
def hz_coppice_wood():
    cv = Canvas(72709)
    rng = cv.rng
    K.sky(cv, 'day', horizon=0.70, clouds=0.3)
    K.hills(cv, 0.58, '#86ae6a', 0.04)
    for (x, s) in ((0.08, 0.30), (0.24, 0.24), (0.90, 0.30), (0.60, 0.22)):
        K.tree(cv, x, 0.72, s, leaf='#6a9e50')
    cv.over('#dcecee', band(0.3, 0.74) * 0.3)
    K.land(cv, '#6a9a3e', 0.72, rough=0.3)
    sx, sb = 0.40, 0.85
    stump = union(rect(sx - 0.16, sb - 0.08, sx + 0.16, sb), ell(sx, sb, 0.16, 0.035), ell(sx, sb - 0.08, 0.16, 0.04))
    cv.shape(stump, '#6e4a2c', bevel=0.03, gloss=0.1, shadow=0.35)
    for (x, y, w) in ((sx - 0.09, sb - 0.085, 0.035), (sx + 0.08, sb - 0.08, 0.03)):
        cv.shape(ell(x, y, w, w * 0.45), '#dcc28c', bevel=0.008, gloss=0.1, shadow=0, outline=0.4)
    segs, leaves = [], []
    for i in range(11):
        t = i / 10.0
        x0 = sx - 0.12 + 0.24 * t
        ang = math.radians(-90 + (t - 0.5) * 46 + (rng.random() - 0.5) * 6)
        L = 0.66 - abs(t - 0.5) * 0.26
        y0 = sb - 0.085
        x1, y1 = x0 + math.cos(ang) * L, y0 + math.sin(ang) * L
        segs.append(((x0, y0), (x1, y1)))
        for k, f in enumerate((0.45, 0.60, 0.74, 0.88, 1.0)):
            px, py = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            side = 1 if (k + i) % 2 else -1
            leaves.append((px, py, math.degrees(ang) + side * 40, side))
    cv.shape(lines(segs, 0.016), '#7d7c46', bevel=0.004, shadow=0.2, outline=0.5, ow=0.007)
    for g, col in ((0, '#5aa83a'), (1, '#7cc84c')):
        lm = Z()
        for idx, (px, py, ad, side) in enumerate(leaves):
            if idx % 2 != g:
                continue
            a = math.radians(ad)
            lx, ly = px + math.cos(a) * 0.035, py + math.sin(a) * 0.035
            lm = union(lm, rot(ell(lx, ly, 0.040, 0.019), -ad, lx, ly))
        cv.shape(lm, col, bevel=0.01, gloss=0.25, shadow=0.15, outline=0.45, ow=0.006)
    for k in range(7):
        x0 = 0.64 + k * 0.023
        p0, p1 = (x0, 0.90), (x0 + 0.115, 0.27)
        cv.shape(line([p0, p1], 0.024), '#b39868' if k % 2 else '#a48858', bevel=0.008, gloss=0.2, shadow=0.25,
                 outline=0.5, ow=0.006)
        cv.shape(ell(x0, 0.90, 0.012, 0.007), '#ead6a2', bevel=0.003, shadow=0, outline=0.35, ow=0.004)
    for t in (0.30, 0.68):
        y = 0.90 - 0.63 * t
        x = 0.64 + 0.115 * t
        cv.shape(line([(x - 0.012, y + 0.004), (x + 0.16, y - 0.006)], 0.016), '#5a4428', bevel=0.004, shadow=0.1,
                 outline=0.45, ow=0.005)
    return fin(cv, 'bronze')


# ============================================================== 10. Faience Workshop (Ancient building)
def hz_faience_workshop():
    cv = Canvas(72710)
    K.interior(cv, '#3a2414', '#b88448', cx=0.5, cy=0.40)
    cv.shape(rect(0.11, 0.78, 0.89, 0.88), vgrad('#e2d2a8', '#a89468', 0.78, 0.88), bevel=0.015, shadow=0.35)
    hip = '#1fa6cf'
    farlegs = union(rrect(0.37, 0.60, 0.46, 0.785, 0.025), rrect(0.71, 0.60, 0.80, 0.785, 0.025))
    cv.shape(farlegs, darken(hip, 0.4), bevel=0.02, gloss=0.3, shadow=0.3)
    body = ell(0.56, 0.54, 0.30, 0.19)
    head = union(ell(0.28, 0.50, 0.12, 0.11), rrect(0.09, 0.45, 0.30, 0.64, 0.07))
    bumps = union(ell(0.135, 0.455, 0.035, 0.03), ell(0.25, 0.41, 0.035, 0.032), ell(0.33, 0.375, 0.022, 0.034))
    nlegs = union(rrect(0.30, 0.62, 0.41, 0.785, 0.03), rrect(0.64, 0.62, 0.75, 0.785, 0.03))
    tail = ell(0.86, 0.50, 0.025, 0.04)
    allm = union(body, head, bumps, nlegs, tail)
    cv.shape(allm, vgrad('#4cc6e6', '#137ea8', 0.36, 0.78), bevel=0.07, depth=1.2, gloss=0.65, shadow=0.4, grad=0)
    lw = 0.012

    def lotus(x, y, s):
        return union(ell(x, y - s * 0.45, s * 0.14, s * 0.45),
                     rot(ell(x - s * 0.24, y - s * 0.36, s * 0.12, s * 0.38), 32, x - s * 0.24, y - s * 0.36),
                     rot(ell(x + s * 0.24, y - s * 0.36, s * 0.12, s * 0.38), -32, x + s * 0.24, y - s * 0.36),
                     ell(x, y, s * 0.30, s * 0.09))
    ink = union(lotus(0.50, 0.50, 0.12), lotus(0.71, 0.47, 0.10), lotus(0.21, 0.56, 0.065),
                line(bez((0.50, 0.50), (0.47, 0.62), (0.53, 0.70)), lw),
                line(bez((0.71, 0.47), (0.76, 0.58), (0.71, 0.68)), lw),
                line(bez((0.60, 0.70), (0.62, 0.62), (0.60, 0.56)), lw),
                ell(0.60, 0.545, 0.022, 0.036),
                ell(0.255, 0.42, 0.012), ell(0.13, 0.455, 0.008, 0.006))
    cv.over('#0c1216', ink * allm * 0.92)
    cv.add('#ffffff', ell(0.44, 0.42, 0.08, 0.03, soft=2) * 0.45)
    return fin(cv, 'bronze')


# ============================================================== 11. Imperial Kilns of Jingdezhen (World Wonder)
def hz_jingdezhen_kilns():
    cv = Canvas(72711)
    if ICON:
        _jdz_icon(cv)
    else:
        _jdz_splash(cv)
    return fin(cv, 'gold', 'gold')


def _jdz_icon(cv):
    rng = cv.rng
    cv.fill(vgrad('#a6b0b8', '#e8e4da', 0.0, 0.80))
    cv.over('#f2f0ea', np.clip((noise(rng, 4, 3) - 0.45) * 2, 0, 1) * 0.4 * band(-1, 0.8))
    K.hills(cv, 0.54, '#97a3a2', 0.05)
    cv.over('#e8e6de', band(0.4, 0.8) * 0.3)
    K.land(cv, '#8c7a60', 0.82, rough=0.25)
    kx, kb = 0.44, 0.83
    dome = ell(kx, kb, 0.37, 0.43) * band(-1, kb)
    cv.shape(dome, '#ad5c3c', bevel=0.12, depth=1.0, gloss=0.1, shadow=0.35)
    rg = Z()
    for k in np.arange(0.30, 1.0, 0.12):
        rg = union(rg, ring(kx, kb, 0.37 * k, 0.43 * k, 0.009))
    cv.mul(rg * dome, 0.3)
    door = union(rect(0.135, 0.68, 0.265, kb), ell(0.20, 0.68, 0.065, 0.065))
    cv.glow(door, '#ff7a20', 0.05, 0.9)
    cv.shape(door, '#ff8a2a', bevel=0.02, depth=-1.0, gloss=0.2, shadow=0, outline=0.6)
    cv.add('#ffe08a', blur(door * band(0.72, 1), 0.01) * door * 0.9)
    wisp(cv, (0.44, 0.42), (0.52, 0.30), (0.46, 0.14), 0.04, '#8a8a88', 0.55)
    vase(cv, 0.65, 0.92, 0.60, wk=1.35)


def dragon_kiln(cv, xa, ya, xb, yb, th):
    """A long brick dragon kiln climbing a slope, stoke holes glowing along its flank, a chimney at the top end."""
    K.puff(cv, xb + 0.005, yb - th - 0.10, 0.035, n=5, col='#d0d0cc', drift=(0.03, -0.035), a=0.7)
    cv.shape(rect(xb - 0.012, yb - th - 0.10, xb + 0.012, yb - th * 0.5), '#8c4a34', bevel=0.004, shadow=0.15,
             outline=0.4, ow=0.002)
    posts = []
    for t in np.arange(0.0, 1.01, 0.12):
        px, py = xa + (xb - xa) * t, ya + (yb - ya) * t
        posts.append(((px, py), (px, py - th * 1.75)))
    cv.shape(lines(posts, 0.003), '#4a3a2c', bevel=0, shadow=0.1, outline=0.35, ow=0.0015)
    cv.shape(line([(xa - 0.02, ya - th * 1.7 + 0.004), (xb + 0.01, yb - th * 1.7)], th * 0.32), '#4a4e56', bevel=0.002,
             gloss=0.25, shadow=0.2, outline=0.45, ow=0.002)
    km = line([(xa, ya - th * 0.5), (xb, yb - th * 0.5)], th)
    cv.shape(km, '#a25a3e', bevel=th * 0.45, depth=1.0, gloss=0.1, shadow=0.25, outline=0.5, ow=0.0025)
    L = math.hypot(xb - xa, yb - ya)
    ux, uy = (xb - xa) / L, (yb - ya) / L
    nx, ny = uy, -ux
    if ny > 0:
        nx, ny = -nx, -ny
    ribs, holes = [], []
    for t in np.arange(0.04, 1.0, 0.035):
        px, py = xa + (xb - xa) * t, ya + (yb - ya) * t - th * 0.5
        ribs.append(((px - nx * th * 0.5, py - ny * th * 0.5), (px + nx * th * 0.5, py + ny * th * 0.5)))
    cv.mul(lines(ribs, 0.0022) * km, 0.4)
    for t in np.arange(0.10, 0.95, 0.105):
        px, py = xa + (xb - xa) * t, ya + (yb - ya) * t - th * 0.25
        holes.append((px, py, th * 0.16, th * 0.13))
    hm = ells(holes)
    cv.over('#2a0c06', hm)
    cv.glow(hm, '#ff7a20', 0.01, 0.8)
    cv.add('#ffb050', hm * 0.7)


def hui_house(cv, x, base, w, h):
    cv.shape(rect(x - w / 2, base - h, x + w / 2, base), '#eceae2', bevel=0.003, shadow=0.2, outline=0.45, ow=0.0022)
    roof = poly([(x - w / 2 - 0.008, base - h + 0.004), (x - w / 2 + 0.012, base - h - 0.022), (x + w / 2 - 0.012, base - h - 0.022),
                 (x + w / 2 + 0.008, base - h + 0.004)])
    cv.shape(roof, '#3a3e46', bevel=0.003, shadow=0.15, outline=0.45, ow=0.0022)
    cv.shape(rect(x - w * 0.12, base - h * 0.5, x + w * 0.12, base), '#3a3028', bevel=0, shadow=0, outline=0.2, ow=0.002)


def sampan(cv, x, y, s, d=1):
    hull = poly([(x - d * s * 0.5, y - s * 0.10), (x + d * s * 0.5, y - s * 0.14), (x + d * s * 0.40, y + s * 0.03),
                 (x - d * s * 0.42, y + s * 0.03)])
    cv.over(darken('#6f8a94', 0.25), ell(x, y + s * 0.05, s * 0.5, s * 0.03) * 0.6)
    cv.shape(hull, '#5a3a24', bevel=0.004, gloss=0.2, shadow=0.15, outline=0.5, ow=0.0022)
    cr = []
    for i, (u, v) in enumerate(((-0.30, 0), (-0.14, 0), (0.02, 0), (-0.22, 1), (-0.06, 1), (0.18, 0))):
        cr.append((x + d * u * s - s * 0.07, y - s * 0.11 - (v + 1) * s * 0.11, x + d * u * s + s * 0.07, y - s * 0.11 - v * s * 0.11))
    for (a, b_, c, e) in cr:
        cv.shape(rect(min(a, c), b_, max(a, c), e), '#c8a46a', bevel=0.002, gloss=0.1, shadow=0.15, outline=0.5,
                 ow=0.0018)
    aw = ell(x + d * s * 0.32, y - s * 0.12, s * 0.13, s * 0.12) * band(-1, y - s * 0.12)
    cv.shape(aw, '#7a6a4a', bevel=0.003, shadow=0.1, outline=0.45, ow=0.002)
    m, hand, (hx, hy), hr = person(cv, x - d * s * 0.42, y - s * 0.10, s * 0.42, d=d, body='#4a6a8a', arm=(150, 160),
                                   arm2=(120, 150), stride=0.1, hat='bun')
    cv.shape(line([(x - d * s * 0.62, y + s * 0.06), (x - d * s * 0.28, y - s * 0.60)], 0.003), '#8a6a44', bevel=0,
             shadow=0, outline=0.4, ow=0.0015)


def porter(cv, x, base, s, d=1, nb=7):
    """A porter in blue cotton carrying a long board of unfired white bowls on his shoulder."""
    m, hand, (hx, hy), hr = person(cv, x, base, s, d=d, body='#3e5f8e', skin='#c8956a', arm=(165, 175), arm2=-15,
                                   stride=0.22, hat='bun', legs='#2e3e5a')
    by = hy - hr * 1.3
    L = s * 0.62
    cv.shape(rect(x - L * 0.55 + d * s * 0.05, by - 0.004, x + L * 0.55 + d * s * 0.05, by + 0.004), '#9a7a52',
             bevel=0.001, shadow=0.2, outline=0.5, ow=0.0018)
    bw = []
    for i in range(nb):
        bx = x - L * 0.5 + d * s * 0.05 + (i + 0.5) * L / nb
        bw.append((bx, by - 0.004, L / nb * 0.42, L / nb * 0.32))
    bm = ells(bw) * band(-1, by - 0.004)
    cv.shape(bm, '#f2f0ea', bevel=0.004, gloss=0.4, shadow=0.15, outline=0.5, ow=0.0018)


def _jdz_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#a8b2b8', '#e4e2da', 0.0, 0.56))
    K.hills(cv, 0.30, '#a2aeb0', 0.07, seed_scale=2)
    cv.over('#e4e4de', band(0.15, 0.6) * 0.35)
    hill = poly([(XMIN - 0.1, 0.66), (XMIN - 0.1, 0.55), (0.10, 0.50), (0.45, 0.42), (0.85, 0.35), (XMAX + 0.1, 0.30),
                 (XMAX + 0.1, 0.66)], soft=1.5)
    hc = vgrad('#82917a', '#5c6c52', 0.30, 0.66) * (0.9 + 0.2 * noise(rng, 20, 3))[..., None]
    cv.over(np.clip(hc, 0, 1), hill)
    for (x, s) in ((-0.20, 0.06), (-0.05, 0.05), (0.62, 0.05), (1.15, 0.06), (0.30, 0.045)):
        K.tree(cv, x, 0.52 - (x + 0.25) * 0.14, s, kind='pine', leaf='#4e6a4a')
    dragon_kiln(cv, -0.18, 0.60, 0.34, 0.47, 0.034)
    dragon_kiln(cv, 0.30, 0.56, 0.86, 0.42, 0.038)
    dragon_kiln(cv, 0.78, 0.58, 1.24, 0.40, 0.036)
    cv.over('#e6e6e0', band(0.3, 0.62) * 0.22)
    for (x, w, h) in ((-0.18, 0.07, 0.04), (-0.08, 0.06, 0.05), (0.10, 0.08, 0.045), (0.22, 0.06, 0.04),
                      (0.56, 0.07, 0.05), (0.68, 0.06, 0.04), (0.96, 0.08, 0.05), (1.10, 0.06, 0.045)):
        hui_house(cv, x, 0.635, w, h)
    river = band(0.625, 0.72)
    cv.over(vgrad('#a6b8bc', '#6e8892', 0.625, 0.72), river)
    gl = (np.sin(YN * 420 + noise(rng, 30, 2) * 6) > 0.85).astype(np.float32)
    cv.add('#ffffff', blur(gl, 0.002) * river * 0.25)
    sampan(cv, -0.08, 0.675, 0.20, 1)
    sampan(cv, 0.40, 0.665, 0.17, -1)
    sampan(cv, 1.06, 0.68, 0.21, -1)
    bank = band(0.705, 1.1)
    cv.over(np.clip(vgrad('#b8a888', '#8a7a5c', 0.70, 1.0) * (0.92 + 0.16 * noise(rng, 24, 2))[..., None], 0, 1), bank)
    cv.over('#f0eeea', band(0.69, 0.72) * 0.25)
    # stacked crates and the porters
    for (x0, y0) in ((1.10, 0.86), (1.16, 0.86), (1.13, 0.81)):
        cv.shape(rect(x0 - 0.03, y0 - 0.05, x0 + 0.03, y0), '#c8a46a', bevel=0.004, shadow=0.3, outline=0.5, ow=0.0025)
    porter(cv, -0.12, 0.95, 0.30, 1)
    porter(cv, 0.06, 0.97, 0.32, 1)
    porter(cv, 0.98, 0.96, 0.31, -1)
    # the table: a finished vase, an unfinished one and the painter
    cv.mul(blur(rect(0.26, 0.84, 0.90, 0.90), 0.01), 0.4)
    tm = union(rect(0.26, 0.795, 0.90, 0.825), rect(0.29, 0.82, 0.31, 0.93), rect(0.85, 0.82, 0.87, 0.93))
    cv.shape(tm, '#5e3c26', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.55, ow=0.0025)
    m, hand, (hx, hy), hr = person(cv, 0.80, 0.94, 0.33, d=-1, body='#3a5a8a', skin='#c8956a', arm=(70, 95),
                                   arm2=(40, 80), stride=0.08, hat='bun', legs='#2e3e5a')
    cv.shape(tm * band(0.795, 0.83), '#6a4630', bevel=0.004, gloss=0.2, shadow=0, outline=0.5, ow=0.0025)
    vase(cv, 0.645, 0.80, 0.21, wk=1.2, decor=0.4)
    if hand is not None:
        cv.shape(line([hand, (0.70, 0.66)], 0.004), '#3a2a1a', bevel=0, shadow=0, outline=0.3, ow=0.0015)
    cv.shape(ell(0.70, 0.66, 0.003), cob_col(), bevel=0, shadow=0, outline=0)
    vase(cv, 0.44, 0.80, 0.31, wk=1.3, decor=1.0)
    for (bx, by) in ((0.31, 0.79), (0.35, 0.79), (0.33, 0.775)):
        cv.shape(ell(bx, by, 0.022, 0.014) * band(-1, by + 0.004), '#eef0f2', bevel=0.004, gloss=0.4, shadow=0.2,
                 outline=0.5, ow=0.0022)


def cob_col():
    return '#1f3d9c'


# ============================================================== 12. Water-Blown Furnace (Medieval building)
def hz_water_blown_furnace():
    cv = Canvas(72712)
    K.sky(cv, 'day', horizon=0.74, clouds=0.3)
    K.hills(cv, 0.60, '#7a9a6a', 0.05)
    K.land(cv, '#76804a', 0.78, rough=0.3)
    water = poly([(0.46, 0.85), (0.97, 0.80), (0.97, 0.93), (0.46, 0.94)])
    cv.shape(water, vgrad('#6ab0e0', '#2a6aa0', 0.80, 0.93), bevel=0.01, gloss=0.4, shadow=0.1)
    fm = poly([(0.08, 0.88), (0.16, 0.30), (0.44, 0.30), (0.52, 0.88)])
    cv.shape(fm, hgrad('#aaa49c', '#66605a', 0.08, 0.52), bevel=0.02, gloss=0.1)
    coursework(cv, fm, 0.06, 0.55, 0.32, 0.88, 0.07, 0.12, k=0.32, lw=0.009)
    cv.glow(ell(0.30, 0.25, 0.12, 0.03), '#ff8a2a', 0.04, 0.85)
    K.puff(cv, 0.31, 0.19, 0.07, n=4, col='#c8c4bc', drift=(0.035, -0.04))
    cv.shape(rect(0.13, 0.25, 0.47, 0.31), '#7a746c', bevel=0.012)
    tap = union(rect(0.235, 0.75, 0.355, 0.88), ell(0.295, 0.75, 0.06, 0.05))
    cv.glow(tap, '#ff8a2a', 0.04, 0.9)
    cv.shape(tap, '#1a0c08', bevel=0.012, depth=-1, shadow=0, outline=0.6)
    cv.add('#ff7a1c', blur(tap, 0.015) * tap * 1.1)
    cv.add('#ffe08a', ell(0.295, 0.86, 0.035, 0.02, soft=2) * 0.9)
    bel = poly([(0.50, 0.60), (0.62, 0.55), (0.62, 0.71), (0.50, 0.66)])
    cv.shape(bel, '#6a4a30', bevel=0.012, gloss=0.2)
    cv.mul(lines([((0.53, 0.59), (0.53, 0.67)), ((0.57, 0.575), (0.57, 0.69))], 0.008) * bel, 0.5)
    wx, wy, wr = 0.72, 0.60, 0.17
    spokes = lines([((wx + wr * math.cos(a), wy + wr * math.sin(a)), (wx - wr * math.cos(a), wy - wr * math.sin(a)))
                    for a in np.linspace(0, math.pi, 4, endpoint=False)], 0.02)
    pads = lines([((wx + wr * math.cos(a), wy + wr * math.sin(a)), (wx + (wr + 0.035) * math.cos(a), wy + (wr + 0.035) * math.sin(a)))
                  for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.026)
    wheel = union(ring(wx, wy, wr, wr, 0.03), ring(wx, wy, wr * 0.62, wr * 0.62, 0.018), spokes, pads)
    cv.shape(wheel, '#8a5a32', bevel=0.008, gloss=0.2, shadow=0.35)
    cv.shape(ell(wx, wy, 0.03), '#3a3a3e', bevel=0.01, gloss=0.4, shadow=0)
    cv.shape(rect(0.70, 0.355, 0.97, 0.39), '#7a5432', bevel=0.008, shadow=0.3)
    fall = union(line(bez((0.72, 0.38), (0.85, 0.40), (0.88, 0.60)), 0.03),
                 line(bez((0.74, 0.38), (0.90, 0.46), (0.86, 0.80)), 0.018))
    cv.over('#7fc4f0', blur(fall, 0.006) * 0.85)
    cv.add('#ffffff', blur(line(bez((0.73, 0.38), (0.86, 0.40), (0.885, 0.56)), 0.008), 0.004) * 0.6)
    return fin(cv, 'bronze')


# ============================================================== 13. Finery Forge (Medieval building)
def hz_finery_forge():
    cv = Canvas(72713)
    K.interior(cv, '#3a2818', '#b07a48', cx=0.40, cy=0.50)
    cv.over(vgrad('#4a3422', '#2a1c12', 0.87, 1.0), band(0.87, 1.1))
    ironc = '#5c6170'
    ax, ay = 0.80, 0.70
    cv.shape(ell(ax, ay, 0.10), '#7a5030', bevel=0.02, gloss=0.2, shadow=0.35)
    cams = lines([((ax + 0.06 * math.cos(a), ay + 0.06 * math.sin(a)), (ax + 0.135 * math.cos(a), ay + 0.135 * math.sin(a)))
                  for a in np.linspace(-math.pi / 2, 1.5 * math.pi, 4, endpoint=False)], 0.04)
    cv.shape(cams, ironc, bevel=0.012, gloss=0.5, shadow=0.3)
    cv.shape(ell(ax, ay, 0.035), '#2a2a2e', bevel=0.01, gloss=0.4, shadow=0)
    cv.shape(rect(0.58, 0.50, 0.68, 0.89), '#7a5030', bevel=0.014, shadow=0.35)
    helve = poly([(0.18, 0.40), (0.88, 0.52), (0.88, 0.585), (0.18, 0.47)])
    cv.shape(helve, hgrad('#b07a46', '#6a4426', 0.18, 0.88), bevel=0.018, gloss=0.25, shadow=0.35)
    cv.shape(union(rect(0.46, 0.43, 0.49, 0.53), rect(0.74, 0.48, 0.77, 0.58)), '#2e2e34', bevel=0.004, shadow=0,
             outline=0.4)
    cv.shape(ell(0.63, 0.515, 0.032), '#2e2e34', bevel=0.01, gloss=0.5, shadow=0)
    cv.shape(rect(0.20, 0.75, 0.48, 0.89), '#6a4428', bevel=0.012, shadow=0.3)
    cv.shape(poly([(0.12, 0.665), (0.54, 0.665), (0.50, 0.75), (0.16, 0.75)]), ironc, bevel=0.016, gloss=0.5, shadow=0.35)
    bar = line([(0.06, 0.655), (0.58, 0.64)], 0.044)
    molten(cv, bar, 0.05)
    head = poly([(0.22, 0.36), (0.40, 0.36), (0.38, 0.632), (0.24, 0.632)])
    cv.shape(head, vgrad('#7a8090', '#3a3e48', 0.36, 0.63), bevel=0.025, gloss=0.55, shadow=0.35, grad=0)
    cv.add('#ff8a2a', head * np.clip((YN - 0.54) / 0.09, 0, 1) * 0.75)
    sparks(cv, 0.31, 0.645, 18, -178, -2, 0.05, 0.14, spread=0.04)
    return fin(cv, 'bronze')


# ============================================================== 14. Iron Lion of Cangzhou (World Wonder)
def iron_lion(cv, cx, base, s, seams=False):
    rng = cv.rng
    P = lambda x, y: (cx + x * s, base - y * s)
    E = lambda x, y, rx, ry: ell(cx + x * s, base - y * s, rx * s, ry * s)
    R = lambda x0, y0, x1, y1: rect(cx + x0 * s, base - y1 * s, cx + x1 * s, base - y0 * s)
    ow = mw(0.008, 0.0028)
    n = noise(rng, 12, 3)
    rust = np.clip((n - 0.48) * 2.5, 0, 1)[..., None] * 0.55
    iron = C('#4a4c52') * (1 - rust) + C('#7c4a2c') * rust
    iron = np.clip(iron * (0.85 + 0.3 * noise(rng, 40, 2)[..., None]), 0, 1)
    # stone platform
    cv.shape(R(-0.50, -0.07, 0.64, 0.0), vgrad('#c2b496', '#8a7c62', base, base + 0.07 * s), bevel=0.01, gloss=0.1,
             shadow=0.35, ow=ow)
    far = union(R(0.05, 0.0, 0.17, 0.40), R(-0.19, 0.0, -0.07, 0.36), E(0.11, 0.035, 0.09, 0.045), E(-0.13, 0.035, 0.09, 0.045))
    cv.shape(far, np.clip(iron * 0.6, 0, 1), bevel=0.02 * s, gloss=0.2, shadow=0.25, ow=ow)
    tail = union(line(bez(P(-0.30, 0.50), P(-0.48, 0.52), P(-0.40, 0.66)), 0.05 * s), E(-0.39, 0.68, 0.05, 0.05))
    body = union(E(-0.03, 0.47, 0.26, 0.18), E(0.16, 0.47, 0.17, 0.22), E(-0.19, 0.45, 0.14, 0.19),
                 R(0.12, 0.02, 0.28, 0.42), R(-0.32, 0.02, -0.17, 0.38), E(0.21, 0.035, 0.105, 0.05), E(-0.24, 0.035, 0.105, 0.05))
    mx, my, mr = 0.32, 0.67, 0.21
    mane = union(E(mx, my, mr, mr), E(0.22, 0.50, 0.13, 0.17))
    curls = []
    for a in range(-170, 171, 26):
        ar = math.radians(a + 90)
        curls.append((cx + (mx + mr * math.cos(ar)) * s, base - (my + mr * math.sin(ar)) * s, 0.055 * s, 0.055 * s))
    for (u, v) in ((0.17, 0.42), (0.21, 0.33), (0.26, 0.40), (0.15, 0.52)):
        curls.append((cx + u * s, base - v * s, 0.05 * s, 0.05 * s))
    mane = union(mane, ells(curls))
    face = union(E(0.50, 0.63, 0.12, 0.10), E(0.44, 0.73, 0.10, 0.065))
    jaw = poly([P(0.38, 0.57), P(0.60, 0.52), P(0.58, 0.455), P(0.40, 0.475)])
    allm = union(tail, body, mane, face, jaw)
    cv.shape(allm, iron, bevel=0.05 * s, depth=1.1, gloss=0.35, shadow=0.4, grad=0.1, ow=ow)
    curlm = Z()
    for (x, y, rr, _) in curls:
        curlm = union(curlm, ring(x, y, rr * 0.55, rr * 0.55, mw(0.009, 0.003)))
    cv.mul(curlm * mane, 0.5)
    mouth = poly([P(0.43, 0.585), P(0.63, 0.605), P(0.62, 0.535), P(0.45, 0.555)])
    cv.shape(mouth, '#2a0e0a', bevel=0, shadow=0, outline=0.5, ow=ow)
    cv.shape(union(E(0.60, 0.59, 0.02, 0.024), E(0.60, 0.535, 0.018, 0.02)), np.clip(iron * 1.4, 0, 1), bevel=0, shadow=0,
             outline=0.3, ow=ow)
    cv.shape(E(0.61, 0.665, 0.04, 0.035), np.clip(iron * 1.2, 0, 1), bevel=0.012 * s, gloss=0.4, shadow=0, outline=0.4, ow=ow)
    cv.shape(E(0.475, 0.715, 0.03, 0.022), '#d8c890', bevel=0, shadow=0, outline=0.55, ow=ow)
    cv.shape(E(0.48, 0.715, 0.014, 0.014), '#141418', bevel=0, shadow=0, outline=0, ow=ow)
    cv.shape(E(0.47, 0.75, 0.05, 0.014), np.clip(iron * 1.3, 0, 1), bevel=0, shadow=0, outline=0.35, ow=ow)
    if seams:
        sl = lines([(P(-0.30, 0.50), P(0.30, 0.50)), (P(-0.32, 0.36), P(0.32, 0.36)), (P(-0.06, 0.28), P(-0.06, 0.60)),
                    (P(0.12, 0.28), P(0.12, 0.62)), (P(-0.20, 0.26), P(-0.20, 0.56))], 0.003)
        cv.mul(sl * body, 0.45)
        cv.add('#a8b0b8', shift(sl, 0.0, 0.002) * body * 0.2)
    # the lotus seat: a wide basin ringed with petals
    bp = []
    for i in range(13):
        t = i / 12.0
        ang = math.pi * t
        bp.append(P(0.0 - 0.235 * math.cos(ang), 0.86 - 0.24 * math.sin(ang) ** 0.7))
    bowl = poly(bp)
    cv.shape(bowl, np.clip(iron * 1.05, 0, 1), bevel=0.05 * s, gloss=0.35, shadow=0.35, ow=ow)
    pet = []
    for x in np.arange(-0.18, 0.20, 0.06):
        yb = 0.86 - 0.20 * (1 - (x / 0.235) ** 2) ** 0.5
        pet.append((cx + x * s, base - (yb + 0.085) * s, 0.027 * s, 0.085 * s))
    pm = ells(pet) * bowl
    cv.shape(pm, np.clip(iron * 1.25, 0, 1), bevel=0.014 * s, gloss=0.45, shadow=0.25, outline=0.35, ow=mw(0.005, 0.002))
    cv.shape(E(0.0, 0.86, 0.235, 0.04), np.clip(iron * 1.2, 0, 1), bevel=0.012 * s, gloss=0.4, shadow=0, ow=ow)
    cv.shape(E(0.0, 0.865, 0.195, 0.025), '#24252a', bevel=0, depth=-1, shadow=0, outline=0.3, ow=ow)


def hz_iron_lion_of_cangzhou():
    cv = Canvas(72714)
    rng = cv.rng
    hz = 0.74 if ICON else 0.62
    cv.fill(vgrad('#aebfcc', '#ece6d6', 0.0, hz))
    cv.over('#ffffff', np.clip((noise(rng, 4, 3) - 0.55) * 2.4, 0, 1) * 0.3 * band(-1, hz))
    cv.shape(band(hz - 0.018, hz + 0.002), '#8a9aa6', bevel=0, shadow=0, outline=0)
    cv.add('#ffffff', band(hz - 0.018, hz - 0.012) * 0.25)
    K.land(cv, '#b39a62', hz, rough=0.3)
    if not ICON:
        for (x, s) in ((-0.20, 0.07), (-0.13, 0.05), (1.10, 0.06), (1.20, 0.08)):
            K.tree(cv, x, hz + 0.01, s, leaf='#7a8a5a')
        iron_lion(cv, 0.50, 0.80, 0.64, seams=True)
        for (x, b_, s, d, rb, arm) in ((0.02, 0.92, 0.17, 1, '#6a5a8a', (150, 160)), (0.11, 0.90, 0.16, 1, '#8a6a4a', 10),
                                       (-0.10, 0.95, 0.18, 1, '#4a6a6a', 0), (0.98, 0.93, 0.17, -1, '#7a4a4a', (120, 150)),
                                       (1.08, 0.91, 0.15, -1, '#5a6a8a', 0)):
            person(cv, x, b_, s, d=d, body=rb, robe=rb, hat='futou', arm=arm, arm2=-10, stride=0.05, legs='#2a2a30')
    else:
        iron_lion(cv, 0.44, 0.85, 0.70)
    return fin(cv, 'gold', 'gold')


# ============================================================== 15. Coke Ovens (Renaissance building)
def hz_coke_ovens():
    cv = Canvas(72715)
    K.sky(cv, 'dusk', horizon=0.80, clouds=0.25, sun=(0.84, 0.66, 0.06, '#ffc070'))
    K.land(cv, '#4a3a2e', 0.80)
    xs = (0.22, 0.50, 0.78)
    for x in xs:
        K.puff(cv, x + 0.01, 0.50, 0.065, n=5, col='#3e3a3a', drift=(0.035, -0.07), a=0.9)
    wallm = rect(0.06, 0.66, 0.94, 0.82)
    cv.shape(wallm, '#7a3a28', bevel=0.012, gloss=0.1)
    coursework(cv, wallm, 0.06, 0.94, 0.66, 0.82, 0.035, 0.07, k=0.3)
    for x in xs:
        dome = ell(x, 0.80, 0.145, 0.22) * band(-1, 0.80)
        cv.shape(dome, '#a04c34', bevel=0.07, depth=1.0, gloss=0.12, shadow=0.35)
        rg = Z()
        for k in (0.35, 0.55, 0.75, 0.92):
            rg = union(rg, ring(x, 0.80, 0.145 * k, 0.22 * k, 0.008))
        cv.mul(rg * dome, 0.3)
        cv.shape(rect(x - 0.022, 0.565, x + 0.022, 0.60), '#3a2a24', bevel=0.006, shadow=0.15)
        door = union(rect(x - 0.045, 0.725, x + 0.045, 0.80), ell(x, 0.725, 0.045, 0.04))
        cv.glow(door, '#ff7a1a', 0.04, 0.9)
        cv.shape(door, '#ff8a26', bevel=0.014, depth=-1.0, gloss=0.2, shadow=0, outline=0.6)
        cv.add('#ffe08a', blur(door * band(0.76, 1), 0.008) * door * 0.9)
    cv.over('#2e241e', band(0.80, 1.1))
    cv.add('#ff8a3a', blur(rect(0.10, 0.80, 0.90, 0.83), 0.02) * 0.35)
    return fin(cv, 'bronze')


# ============================================================== 16. The Iron Bridge (World Wonder)
def woods(cv, pts, col, light='#a8c878', k=1.0):
    """A wooded side of the gorge: crown behind crown (kit_scenery.woods); k < 0.9 = far away."""
    q = int(abs(pts[0][0]) * 977 + abs(pts[1][1]) * 313)
    m = poly(KS.crest(pts, q % 97, rough=0.12, b=len(pts) - 2), soft=1.2)
    noise(cv.rng, 26, 3)
    noise(cv.rng, 60, 2)
    far = k < 0.9
    KS.woods(cv, m, lighten(col, 0.10), mw(0.048, 0.013 if far else 0.0285), q % 89, grow=1.0, y0=0.5, a=0.9 if far else 1.0, other=mix(col, '#b0a848', 0.45), share=0.32)
    KS.rock_face(cv, m, q % 83, a=0.35 if far else 0.62, ribs=0.9)
    return m


def hz_iron_bridge():
    cv = Canvas(72716)
    rng = cv.rng
    yw = 0.72
    cv.fill(vgrad('#c8c0a4', '#f0e4c2', 0.0, yw))
    cv.add('#fff0c8', np.clip(1 - np.sqrt((XN - 0.62) ** 2 + (YN - 0.30) ** 2) / 0.5, 0, 1) ** 2 * 0.5)
    # the gorge: distant slopes, smoke of the furnaces beyond, wooded sides
    woods(cv, [(0.88, 0.40), (0.70, 0.52), (0.46, 0.66), (0.44, yw), (0.88, yw)], '#a4aa8a', '#e0e2c0', 0.4)
    cv.over('#efe4c4', band(0.35, yw) * 0.3)
    woods(cv, [(0.12, 0.42), (0.30, 0.52), (0.60, 0.68), (0.62, yw), (0.12, yw)], '#8a9a72', '#d8dcb0', 0.5)
    if not ICON:
        for (x, y, s) in ((0.50, 0.60, 0.045), (0.57, 0.58, 0.055), (0.64, 0.56, 0.04)):
            K.puff(cv, x, y, s, n=7, col='#8e887e', drift=(0.02, -0.045), a=0.7)
    cv.over('#efe4c4', band(0.40, yw) * 0.5)
    woods(cv, [(XMIN - 0.1, 0.10), (-0.05, 0.16), (0.10, 0.30), (0.20, 0.50), (0.30, yw + 0.01), (XMIN - 0.1, yw + 0.01)],
          '#4f6e34')
    woods(cv, [(XMAX + 0.1, 0.08), (1.05, 0.14), (0.90, 0.28), (0.80, 0.50), (0.70, yw + 0.01), (XMAX + 0.1, yw + 0.01)],
          '#4a6a32')
    river = band(yw, 1.1)
    cv.over(vgrad('#8a6c48', '#5a4630', yw, 1.0), river)
    gl = (np.sin(YN * 300 + noise(rng, 20, 2) * 5) > 0.8).astype(np.float32)
    cv.add('#f0dcb0', blur(gl, 0.002) * river * 0.18)
    # bridge geometry
    cx, R1 = 0.5, 0.34
    crown = yw - R1
    lw = mw(0.022, 0.009)
    R2, R3 = 0.52, 0.85

    def arc_y(Rk, x):
        return crown + Rk - math.sqrt(max(0.0, Rk * Rk - (x - cx) ** 2))

    def deck_y(x):
        return crown - 0.010 + 0.055 * ((x - cx) / 0.46) ** 2
    ribs = arc(cx, yw, R1, R1, 180, 360, lw * 1.5)
    for Rk in (R2, R3):
        h = math.degrees(math.asin(R1 / Rk))
        ribs = union(ribs, arc(cx, crown + Rk, Rk, Rk, 270 - h, 270 + h, lw))
    xd = np.linspace(cx - 0.47, cx + 0.47, 30)
    deckpts = [(x, deck_y(x)) for x in xd]
    deck = line(deckpts, lw * 1.6)
    rail = line([(x, y - mw(0.035, 0.022)) for (x, y) in deckpts], lw * 0.7)
    bal = lines([((x, deck_y(x)), (x, deck_y(x) - mw(0.035, 0.022))) for x in np.linspace(cx - 0.45, cx + 0.45, mw(13, 31))],
                lw * 0.45)
    ups = lines([((cx - R1, yw), (cx - R1, deck_y(cx - R1))), ((cx + R1, yw), (cx + R1, deck_y(cx + R1)))], lw * 1.2)
    rings = []
    for sg in (-1, 1):
        for (ya, yb) in ((lambda x: deck_y(x), lambda x: arc_y(R3, x)), (lambda x: arc_y(R2, x), lambda x: arc_y(R1, x) if abs(x - cx) < R1 else yw)):
            x = cx + sg * (R1 - 0.045)
            a_, b_ = ya(x), yb(x)
            rr = max(0.008, min(0.04, (b_ - a_) / 2 - lw * 0.6))
            rings.append(ring(x, (a_ + b_) / 2, rr, rr, lw * 0.7))
    radial = []
    for x in (cx - 0.22, cx - 0.12, cx + 0.12, cx + 0.22):
        radial.append(((x, deck_y(x)), (x, arc_y(R1, x))))
    frame = union(ribs, ups, *rings, lines(radial, lw * 0.5))
    iron = union(frame, deck, rail, bal)
    # stone abutments
    abut = union(poly([(cx - R1 - 0.13, deck_y(cx - R1 - 0.13) + 0.01), (cx - R1 + 0.005, deck_y(cx - R1) + 0.01),
                       (cx - R1 + 0.01, yw + 0.02), (cx - R1 - 0.16, yw + 0.02)]),
                 poly([(cx + R1 + 0.13, deck_y(cx + R1 + 0.13) + 0.01), (cx + R1 - 0.005, deck_y(cx + R1) + 0.01),
                       (cx + R1 - 0.01, yw + 0.02), (cx + R1 + 0.16, yw + 0.02)]))
    refl = mirror(union(iron, abut), yw) * band(yw, 1.2)
    ripple = 0.55 + 0.45 * (np.sin(YN * mw(240, 520) + noise(rng, 30, 2) * 4) > -0.3)
    cv.over('#2a2018', refl * ripple * 0.55)
    # the five parallel ribs, the four behind the front one seen slightly from below the downstream side
    ddx, ddy = mw(0.013, 0.0075), mw(-0.009, -0.005)
    legs = lines([((cx - R1, yw - 0.01), (cx - R1, yw + 0.08)), ((cx + R1, yw - 0.01), (cx + R1, yw + 0.08))], lw * 1.5)
    for k in ((2, 1) if ICON else (4, 3, 2, 1)):
        cv.shape(shift(union(frame, legs), k * ddx, k * ddy) * band(-1, yw),mix('#1e1e22', '#7a7466', 0.10 * k + 0.1), bevel=0, gloss=0, shadow=0,
                 outline=0.3, ow=mw(0.005, 0.002), grad=0)
    if not ICON:
        trow(cv, 0.30, 0.745, 0.26, 1)
    cv.shape(abut, vgrad('#a08e72', '#6e5e48', crown, yw), bevel=mw(0.012, 0.005), gloss=0.1, shadow=0.3,
             ow=mw(0.008, 0.003))
    coursework(cv, abut, 0.0, 1.0, crown, yw + 0.02, mw(0.06, 0.03), mw(0.09, 0.05), k=0.3)
    cv.shape(iron, '#1e1e22', bevel=mw(0.006, 0.003), gloss=0.45, shadow=0.3, outline=0.5, ow=mw(0.006, 0.0025),
             sh_off=(mw(0.008, 0.004), mw(0.012, 0.006)), sh_blur=mw(0.01, 0.005), grad=0)
    cv.add('#d8c8a0', np.clip(iron - shift(iron, 0.0, mw(0.004, 0.002)), 0, 1) * 0.35)
    if not ICON:
        woods(cv, [(XMIN - 0.1, 0.76), (-0.05, 0.75), (0.08, 0.82), (0.12, 1.1), (XMIN - 0.1, 1.1)], '#4a6a30')
        woods(cv, [(XMAX + 0.1, 0.74), (1.06, 0.75), (0.92, 0.84), (0.88, 1.1), (XMAX + 0.1, 1.1)], '#466630')
        horse_cart(cv, 0.44, deck_y(0.44) - 0.012, 0.11, 1)
        for (x, d, col) in ((0.27, 1, '#5a3a2a'), (0.33, 1, '#3a4a5a'), (0.66, -1, '#6a2a2a'), (0.74, -1, '#3a3a3a')):
            person(cv, x, deck_y(x) - 0.012, 0.075, d=d, body=col, hat='tricorn', arm=10, arm2=-10, stride=0.18,
                   legs='#2a2420')
    return fin(cv, 'gold', 'gold')


def trow(cv, x, y, s, d=1):
    """A Severn trow: a broad wooden barge with one mast and a square sail."""
    cv.over('#3a2e22', ell(x, y + s * 0.06, s * 0.5, s * 0.03) * 0.5)
    hull = poly([(x - s * 0.50, y - s * 0.05), (x + s * 0.50, y - s * 0.09), (x + s * 0.42, y + s * 0.04), (x - s * 0.44, y + s * 0.04)])
    cv.shape(rect(x - s * 0.012, y - s * 0.78, x + s * 0.012, y - s * 0.05), '#4a3626', bevel=0, shadow=0.1, outline=0.4,
             ow=0.002)
    sail = poly([(x - s * 0.22, y - s * 0.72), (x + s * 0.20, y - s * 0.72), (x + s * 0.24, y - s * 0.16), (x - s * 0.25, y - s * 0.16)])
    cv.shape(sail, vgrad('#d8bc8a', '#a88a5e', y - s * 0.72, y - s * 0.16), bevel=0.004, gloss=0.1, shadow=0.15,
             outline=0.45, ow=0.0022)
    cv.shape(hull, '#4a3424', bevel=0.004, gloss=0.2, shadow=0.15, outline=0.5, ow=0.0022)
    person(cv, x + d * s * 0.36, y - s * 0.06, s * 0.30, d=-d, body='#5a4a3a', arm=(60, 80), arm2=0, stride=0.05,
           hat='tricorn')


def horse_cart(cv, x, base, s, d=1, horse='#6a4228', cart='#7a5a3a'):
    ow = 0.0022
    hx = x + d * s * 0.42
    legs = lines([((hx - d * s * 0.16, base - s * 0.48), (hx - d * s * 0.18, base)),
                  ((hx - d * s * 0.10, base - s * 0.48), (hx - d * s * 0.06, base)),
                  ((hx + d * s * 0.10, base - s * 0.48), (hx + d * s * 0.12, base)),
                  ((hx + d * s * 0.16, base - s * 0.48), (hx + d * s * 0.20, base))], s * 0.05)
    body = ell(hx, base - s * 0.55, s * 0.24, s * 0.12)
    neck = poly([(hx + d * s * 0.12, base - s * 0.62), (hx + d * s * 0.22, base - s * 0.48), (hx + d * s * 0.36, base - s * 0.80),
                 (hx + d * s * 0.28, base - s * 0.88)])
    head = rot(ell(hx + d * s * 0.38, base - s * 0.80, s * 0.11, s * 0.05), -d * 35, hx + d * s * 0.38, base - s * 0.80)
    tail = line([(hx - d * s * 0.22, base - s * 0.58), (hx - d * s * 0.30, base - s * 0.36)], s * 0.05)
    cv.shape(union(legs, body, neck, head, tail), horse, bevel=0.002, gloss=0.2, shadow=0.2, outline=0.5, ow=ow)
    cv.shape(line([(x - d * s * 0.05, base - s * 0.50), (hx + d * s * 0.1, base - s * 0.55)], s * 0.03), '#4a3424',
             bevel=0, shadow=0, outline=0.4, ow=ow)
    cv.shape(rect(x - s * 0.36, base - s * 0.66, x + s * 0.06, base - s * 0.36), cart, bevel=0.003, gloss=0.1, shadow=0.2,
             outline=0.5, ow=ow)
    cv.shape(union(ring(x - d * s * 0.14, base - s * 0.22, s * 0.21, s * 0.21, s * 0.045),
                   lines([((x - d * s * 0.14, base - s * 0.43), (x - d * s * 0.14, base - s * 0.01)),
                          ((x - d * s * 0.35, base - s * 0.22), (x + d * s * 0.07, base - s * 0.22))], s * 0.025)),
             '#3a2a1c', bevel=0, shadow=0.15, outline=0.45, ow=ow)


# ============================================================== 17. Freiberg Mining Academy (National Wonder)
def hz_freiberg_mining_academy():
    cv = Canvas(72717)
    if ICON:
        _fb_icon(cv)
    else:
        _fb_splash(cv)
    return fin(cv, 'silver', 'silver')


def tool_masks(cx, cy, L, below, kind):
    """Upright Schlaegel (kind 'hammer') or Eisen ('iron') about pivot (cx, cy): returns (handle, head)."""
    top = cy - L
    hw = 0.024
    handle = rrect(cx - hw, top, cx + hw, cy + below, hw)
    if kind == 'hammer':
        head = poly([(cx - 0.12, top - 0.055), (cx + 0.12, top - 0.050), (cx + 0.11, top + 0.045), (cx - 0.11, top + 0.045)])
        head = union(head, rect(cx - 0.125, top - 0.06, cx - 0.105, top + 0.05), rect(cx + 0.105, top - 0.055, cx + 0.125, top + 0.05))
    else:
        head = poly([(cx - 0.06, top - 0.045), (cx + 0.04, top - 0.045), (cx + 0.17, top - 0.005), (cx + 0.04, top + 0.04),
                     (cx - 0.06, top + 0.04)])
    return handle, head


def _fb_icon(cv):
    field(cv, '#24242a', '#08080a', hot='#6a5420', cy=0.46, k=0.5)
    X.book(cv, 0.50, 0.74, 0.58, cover='#16161a', pages='#f2ead6')
    px, py, L, below, ang = 0.54, 0.50, 0.30, 0.25, 34
    gold = agrad('#fff0a8', '#b07a1c', 50)
    ironc = agrad('#6a6e78', '#1c1e24', 50)
    for kind, a in (('iron', ang), ('hammer', -ang)):
        hm, hd = tool_masks(px, py, L, below, kind)
        hm, hd = rot(hm, a, px, py), rot(hd, a, px, py)
        cv.shape(hm, '#c8962e', bevel=0.016, gloss=0.5, shadow=0.4)
        cv.shape(hd, ironc, bevel=0.02, gloss=0.6, shadow=0.35, grad=0)
        cv.add('#ffd870', np.clip(hd - shift(hd, 0.006, 0.008), 0, 1) * 0.6)
    cv.shape(ell(px, py, 0.03), gold, bevel=0.012, gloss=0.7, shadow=0.2, grad=0)


def town_house(cv, x, base, w, h, col, roofc='#4e5560'):
    cv.shape(rect(x - w / 2, base - h, x + w / 2, base), col, bevel=0.004, gloss=0.1, shadow=0.25, outline=0.45, ow=0.0025)
    cv.shape(poly([(x - w / 2 - 0.01, base - h + 0.004), (x, base - h - w * 0.75), (x + w / 2 + 0.01, base - h + 0.004)]),
             roofc, bevel=0.005, gloss=0.2, shadow=0.2, outline=0.45, ow=0.0025)
    win = []
    for r_ in range(2):
        for c_ in range(3):
            wx = x - w * 0.32 + c_ * w * 0.32
            wy = base - h + 0.02 + r_ * h * 0.42
            win.append((wx - w * 0.07, wy, wx + w * 0.07, wy + h * 0.2))
    cv.shape(rects(win), '#3a4656', bevel=0, shadow=0, outline=0.3, ow=0.002)


def headframe(cv, x, base, h):
    """A Saxon mine shaft: a timber head frame with its rope wheel over a small steep-roofed shaft house."""
    cv.shape(poly([(x - 0.07, base), (x - 0.07, base - 0.05), (x, base - 0.10), (x + 0.07, base - 0.05), (x + 0.07, base)]),
             '#6a5444', bevel=0.004, shadow=0.2, outline=0.45, ow=0.0025)
    fr = lines([((x - 0.045, base - 0.05), (x - 0.01, base - h)), ((x + 0.045, base - 0.05), (x + 0.01, base - h)),
                ((x - 0.035, base - h * 0.45), (x + 0.035, base - h * 0.45)), ((x - 0.04, base - 0.06), (x + 0.025, base - h * 0.7)),
                ((x + 0.04, base - 0.06), (x - 0.025, base - h * 0.7))], 0.006)
    cv.shape(fr, '#4a3a2c', bevel=0, shadow=0.15, outline=0.45, ow=0.002)
    cv.shape(union(ring(x, base - h, 0.03, 0.03, 0.006), lines([((x - 0.03, base - h), (x + 0.03, base - h)),
                                                               ((x, base - h - 0.03), (x, base - h + 0.03))], 0.003)),
             '#3a3a3e', bevel=0, shadow=0.1, outline=0.4, ow=0.002)


def _fb_splash(cv):
    rng = cv.rng
    K.sky(cv, 'day', horizon=0.62, clouds=0.35)
    K.hills(cv, 0.40, '#6f9a5a', 0.05, seed_scale=2)
    headframe(cv, 0.06, 0.43, 0.17)
    headframe(cv, 1.12, 0.45, 0.14)
    K.hills(cv, 0.52, '#5a8a4a', 0.04)
    for (x, w, h, col) in ((-0.20, 0.15, 0.20, '#efe6d2'), (-0.05, 0.12, 0.24, '#e6d8bc'), (0.95, 0.13, 0.22, '#f0e2c8'),
                           (1.11, 0.16, 0.19, '#e4dccc')):
        town_house(cv, x, 0.80, w, h, col)
    # the academy
    x0, x1, base, eave = 0.16, 0.84, 0.80, 0.42
    wall = rect(x0, eave, x1, base)
    cv.shape(wall, vgrad('#f6f2e8', '#ddd6c6', eave, base), bevel=0.006, gloss=0.1, shadow=0.35, outline=0.5, ow=0.003)
    risalit = rect(0.41, eave - 0.02, 0.59, base)
    cv.shape(risalit, vgrad('#fbf8f0', '#e6dfd0', eave, base), bevel=0.006, gloss=0.1, shadow=0.3, outline=0.5, ow=0.003)
    cv.shape(union(rect(x0, eave - 0.012, x1, eave + 0.004), rect(x0, 0.665, x1, 0.672)), '#c8bea8', bevel=0.002, shadow=0.1,
             outline=0.35, ow=0.002)
    roof1 = poly([(x0 - 0.015, eave - 0.01), (x1 + 0.015, eave - 0.01), (x1 - 0.03, 0.27), (x0 + 0.03, 0.27)])
    roof2 = poly([(x0 + 0.03, 0.275), (x1 - 0.03, 0.275), (x1 - 0.08, 0.215), (x0 + 0.08, 0.215)])
    cv.shape(roof1, vgrad('#646c78', '#4a5160', 0.27, eave), bevel=0.006, gloss=0.25, shadow=0.25, outline=0.5, ow=0.003)
    cv.shape(roof2, '#5a616c', bevel=0.005, gloss=0.25, shadow=0.15, outline=0.5, ow=0.003)
    gable = union(poly([(0.40, eave - 0.015), (0.60, eave - 0.015), (0.58, 0.31), (0.42, 0.31)]),
                  ell(0.50, 0.31, 0.08, 0.06) * band(-1, 0.31))
    cv.shape(gable, '#f8f4ea', bevel=0.005, gloss=0.1, shadow=0.25, outline=0.5, ow=0.003)
    cv.shape(ell(0.50, 0.345, 0.025), '#3a4656', bevel=0.003, shadow=0, outline=0.4, ow=0.002)
    for dx in (0.24, 0.32, 0.68, 0.76):
        dm = union(rect(dx - 0.018, 0.30, dx + 0.018, 0.345), poly([(dx - 0.024, 0.302), (dx, 0.282), (dx + 0.024, 0.302)]))
        cv.shape(dm, '#e8e2d4', bevel=0.003, shadow=0.15, outline=0.45, ow=0.002)
        cv.shape(rect(dx - 0.01, 0.31, dx + 0.01, 0.34), '#3a4656', bevel=0, shadow=0, outline=0.3, ow=0.0015)
    win = []
    cols = (0.21, 0.28, 0.35, 0.45, 0.55, 0.65, 0.72, 0.79)
    for (wy0, wy1) in ((0.45, 0.53), (0.56, 0.64)):
        for wx in cols:
            win.append((wx - 0.022, wy0, wx + 0.022, wy1))
    for wx in (0.21, 0.28, 0.35):
        win.append((wx - 0.022, 0.69, wx + 0.022, 0.775))
    wm = rects(win)
    cv.shape(wm, vgrad('#4a5a6e', '#2a3444', 0.45, 0.78), bevel=0.003, depth=-1, gloss=0.2, shadow=0, outline=0.45, ow=0.002)
    cv.add('#c8dcf0', wm * np.clip((0.5 - (XN * 3 % 0.5)), 0, 1) * 0.1)
    cv.shape(union(ell(0.50, 0.70, 0.035, 0.03) * band(-1, 0.70), rect(0.465, 0.70, 0.535, 0.80)), '#4a3428', bevel=0.004,
             depth=-1, gloss=0.2, shadow=0, outline=0.5, ow=0.0025)
    # the lecture-room window: a professor holds up a mineral to students
    lw0, lw1, ly0, ly1 = 0.615, 0.785, 0.685, 0.79
    lwin = union(rect(lw0, ly0, lw1, ly1), ell((lw0 + lw1) / 2, ly0, (lw1 - lw0) / 2, 0.035) * band(-1, ly0))
    cv.shape(lwin, rgrad(0.70, 0.70, 0.16, '#ffe2a0', '#c08a4a'), bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.6,
             ow=0.003)
    sub_img = cv.img.copy()
    cv.shape(rect(0.62, 0.70, 0.78, 0.715), '#7a5434', bevel=0, shadow=0, outline=0.3, ow=0.0015)
    m, hand, (hx, hy), hr = person(cv, 0.665, 0.79, 0.12, d=1, body='#2a2a34', skin='#e0b48e', arm=(150, 170), arm2=0,
                                   stride=0.05, hat='wig')
    if hand is not None:
        crystal(cv, hand[0] - 0.002, hand[1] + 0.002, 0.026, 0.006, -80, '#c8a8f0')
        cv.glow(ell(hand[0], hand[1] - 0.01, 0.01), '#ffffff', 0.01, 0.6)
    heads = []
    for (sx, sy) in ((0.70, 0.765), (0.735, 0.77), (0.765, 0.762), (0.635, 0.775)):
        heads.append((sx, sy, 0.012, 0.013))
        cv.shape(ell(sx, sy + 0.03, 0.024, 0.022), '#1e1e26', bevel=0.002, shadow=0, outline=0.3, ow=0.0015)
    cv.shape(ells(heads), '#5a4030', bevel=0.002, shadow=0, outline=0.3, ow=0.0015)
    cv.img = sub_img * (1 - lwin[..., None]) + cv.img * lwin[..., None]
    cv.shape(union(rect(0.698, ly0 - 0.03, 0.702, ly1), rect(lw0, 0.735, lw1, 0.739)), '#e8e2d4', bevel=0, shadow=0,
             outline=0.3, ow=0.0012)
    # the cobbled square
    sq = band(0.80, 1.1)
    cv.over('#5e5850', sq)
    cb = []
    y = 0.805
    row = 0
    while y < 1.02:
        st = 0.012 + (y - 0.80) * 0.08
        off = st * 0.5 * (row % 2)
        x = XMIN - 0.05 + off
        while x < XMAX + 0.05:
            cb.append((x + (rng.random() - 0.5) * st * 0.2, y + st * 0.3, st * 0.44, st * 0.30))
            x += st
        y += st * 0.62
        row += 1
    cm = ells(cb, soft=0.8)
    cv.over(np.clip(C('#9a9286') * (0.85 + 0.3 * noise(rng, 40, 2))[..., None], 0, 1), cm * sq)
    cv.add('#ffffff', np.clip(cm - shift(cm, 0, 0.003), 0, 1) * sq * 0.25)
    cv.over('#f0ece0', band(0.79, 0.80) * 0.4)
    # miners in black with lanterns
    for (x, b_, s, d) in ((0.04, 0.97, 0.22, 1), (0.13, 0.95, 0.21, 1), (0.93, 0.98, 0.23, -1), (-0.14, 0.93, 0.19, 1)):
        m, hand, (hx, hy), hr = person(cv, x, b_, s, d=d, body='#1c1c22', skin='#d8a882', arm=(40, 40), arm2=-15,
                                       stride=0.2, hat='schacht', legs='#141418')
        cv.shape(ells([(x + d * s * 0.04, b_ - s * (0.70 - 0.08 * k), s * 0.012, s * 0.012) for k in range(3)]), '#e8b840',
                 bevel=0, shadow=0, outline=0.2, ow=0.0015)
        if hand is not None:
            lx, ly = hand[0], hand[1] + s * 0.06
            cv.shape(rrect(lx - s * 0.03, ly - s * 0.04, lx + s * 0.03, ly + s * 0.04, s * 0.01), '#6a5a3a', bevel=0.002,
                     shadow=0.1, outline=0.4, ow=0.0015)
            glowdot(cv, lx, ly, s * 0.022, '#ffc850', g=4.0, strength=0.9)


# ============================================================== 18. Rubber Goods Works (Industrial building)
def hz_rubber_goods_works():
    cv = Canvas(72718)
    K.interior(cv, '#3a2414', '#b07a42', cx=0.5, cy=0.40)
    fl = band(0.72, 1.1)
    cv.over(vgrad('#6e4c30', '#3a2818', 0.72, 1.0), fl)
    cv.mul(lines([((-0.1, y), (1.1, y)) for y in (0.78, 0.85, 0.93)], 0.008), 0.35)
    cx, cy = 0.33, 0.80
    for k in range(3):
        y = cy - k * 0.045
        m = ring(cx, y, 0.21 - k * 0.012, 0.085 - k * 0.005, 0.05)
        cv.shape(m, '#242428', bevel=0.022, depth=1.3, gloss=0.6, shadow=0.4)
    hose = line(bez((0.52, 0.71), (0.60, 0.52), (0.44, 0.38)), 0.05)
    cv.shape(hose, '#242428', bevel=0.022, depth=1.3, gloss=0.6, shadow=0.35)
    cv.shape(taper((0.455, 0.395), (0.33, 0.27), 0.034, 0.016), hgrad('#ffe08a', '#a8761e', 0.33, 0.46), bevel=0.012,
             gloss=0.8, shadow=0.3, grad=0)
    cv.shape(taper((0.47, 0.41), (0.435, 0.375), 0.04, 0.04), '#c8922a', bevel=0.01, gloss=0.7, shadow=0, grad=0)
    boot = poly([(0.62, 0.28), (0.80, 0.28), (0.79, 0.66), (0.86, 0.72), (0.89, 0.79), (0.88, 0.86), (0.61, 0.86),
                 (0.60, 0.80)])
    cv.shape(boot, '#26262a', bevel=0.05, depth=1.2, gloss=0.6, shadow=0.4)
    cv.shape(ell(0.71, 0.285, 0.088, 0.022), '#0e0e10', bevel=0.006, depth=-1, gloss=0, shadow=0, outline=0.5)
    cv.shape(rect(0.605, 0.835, 0.885, 0.862) * boot, '#121214', bevel=0.004, gloss=0.2, shadow=0, outline=0.3)
    cv.add('#ffffff', rect(0.645, 0.33, 0.665, 0.62, soft=2) * 0.35)
    return fin(cv, 'steel')


# ============================================================== 19. Electrolytic Refinery (Industrial building)
def hz_electrolytic_refinery():
    cv = Canvas(72719)
    field(cv, '#3a424c', '#14181e', hot='#5a6a7a', cy=0.40, k=0.45)
    x0, x1, yt, yb = 0.11, 0.89, 0.44, 0.87
    cv.shape(rect(x0, yt, x1, yb), '#1e2a36', bevel=0.012, shadow=0.45)
    liq = rect(x0 + 0.03, 0.50, x1 - 0.03, yb - 0.03)
    cv.over(vgrad('#3ab4f4', '#0c3e8a', 0.50, yb), liq)
    for i in range(5):
        px = 0.20 + i * 0.15
        col = '#ec8c48' if i % 2 == 0 else '#9a5c36'
        cv.shape(rect(px - 0.045, 0.31, px + 0.045, 0.81), vgrad(lighten(col, 0.1), darken(col, 0.2), 0.31, 0.81),
                 bevel=0.012, gloss=0.55, shadow=0.3)
        cv.shape(union(rect(px - 0.062, 0.285, px - 0.035, 0.32), rect(px + 0.035, 0.285, px + 0.062, 0.32)), '#c87a3a',
                 bevel=0.004, gloss=0.4, shadow=0)
    cv.over('#2aa0f0', liq * 0.55)
    cv.add('#c8f0ff', rect(x0 + 0.03, 0.495, x1 - 0.03, 0.51) * 0.55)
    walls = sub(rect(x0, yt, x1, yb), rect(x0 + 0.03, yt - 0.1, x1 - 0.03, yb - 0.03))
    cv.shape(walls, '#5a6470', bevel=0.012, gloss=0.3)
    cv.shape(rrect(0.07, 0.27, 0.93, 0.305, 0.012), hgrad('#ffd890', '#b8761e', 0.07, 0.93), bevel=0.012, gloss=0.7,
             shadow=0.35, grad=0)
    cv.shape(line(bez((0.92, 0.29), (0.98, 0.16), (0.84, 0.13)), 0.016), '#c8782e', bevel=0.005, gloss=0.5, shadow=0.25)
    cv.shape(rrect(0.70, 0.10, 0.80, 0.16, 0.01), '#d8a840', bevel=0.01, gloss=0.6, shadow=0.3)
    sx, sy = 0.82, 0.13
    cv.glow(ell(sx, sy, 0.03), '#8fd8ff', 0.04, 1.0)
    cv.shape(star(sx, sy, 0.045, 4, 0.3), '#ffffff', bevel=0.004, gloss=0.4, shadow=0, outline=0.2)
    cv.add('#ffffff', rect(x0 + 0.045, 0.53, x0 + 0.06, yb - 0.05, soft=2) * 0.3)
    return fin(cv, 'steel')


# ============================================================== 20. Alumina Refinery (Industrial building)
def hz_alumina_refinery():
    cv = Canvas(72720)
    K.sky(cv, 'day', horizon=0.72, clouds=0.2)
    K.land(cv, '#a4a29a', 0.72, rough=0.15)
    tx0, tx1 = 0.40, 0.52
    cv.shape(rect(tx0, 0.42, tx1, 0.74), cylf('#d8dce0', (tx0 + tx1) / 2, 0, (tx1 - tx0) / 2), bevel=0, shadow=0.3, grad=0)
    cv.shape(ell((tx0 + tx1) / 2, 0.42, (tx1 - tx0) / 2, 0.015), '#eef0f2', bevel=0, shadow=0, outline=0.4)
    sx0, sx1, st, sb = 0.13, 0.37, 0.22, 0.78
    scx, sr = (sx0 + sx1) / 2, (sx1 - sx0) / 2
    cv.shape(rect(sx0, st, sx1, sb), cylf('#f4f4f0', scx, 0, sr, spec=0.25, amb=0.55), bevel=0, shadow=0.4, grad=0)
    cv.mul(rects([(sx0, y, sx1, y + 0.008) for y in (0.34, 0.48, 0.62)]), 0.2)
    cv.shape(poly([(sx0 - 0.01, st + 0.004), (scx, st - 0.09), (sx1 + 0.01, st + 0.004)]),
             cylf('#e8eaec', scx, 0, sr + 0.01, spec=0.2, amb=0.5), bevel=0, shadow=0.15, grad=0)
    cv.shape(line([(0.36, 0.27), (0.73, 0.50)], 0.026), '#6a7480', bevel=0.004, gloss=0.3, shadow=0.3)
    cv.mul(lines([((x, 0.27 + (x - 0.36) * 0.62 - 0.01), (x + 0.03, 0.27 + (x + 0.03 - 0.36) * 0.62 + 0.01))
                  for x in np.arange(0.38, 0.70, 0.05)], 0.006) * line([(0.36, 0.27), (0.73, 0.50)], 0.026), 0.5)
    cv.shape(rect(0.70, 0.50, 0.725, 0.56), '#4a525c', bevel=0.003, shadow=0.1)
    mound = []
    for i in range(25):
        t = i / 24.0
        x = 0.45 + 0.48 * t
        y = 0.77 - 0.24 * math.sin(math.pi * t) ** 0.8
        mound.append((x, y))
    pile = poly(mound + [(0.93, 0.78), (0.45, 0.78)])
    cv.shape(pile, hgrad('#ffffff', '#c8ccd2', 0.5, 0.95), bevel=0.08, depth=0.8, gloss=0.15, shadow=0.35, grad=0)
    cv.shape(ell(0.52, 0.875, 0.45, 0.085), '#8a7a66', bevel=0.012, gloss=0.1, shadow=0.3)
    pond = ell(0.52, 0.875, 0.40, 0.06)
    cv.shape(pond, vgrad('#c4542c', '#7a2a16', 0.82, 0.93), bevel=0.012, depth=-1.0, gloss=0.3, shadow=0, outline=0.5)
    cv.add('#ffb090', ell(0.40, 0.86, 0.10, 0.012, soft=2) * 0.4)
    return fin(cv, 'steel')


# ============================================================== 21. Rare Earth Separation Plant (Information building)
def hz_rare_earth_separation_plant():
    cv = Canvas(72721)
    field(cv, '#6a7480', '#2c323a', hot='#a8b2be', cy=0.38, k=0.4)
    cv.shape(rect(0.06, 0.80, 0.94, 0.855), '#4a525c', bevel=0.01, gloss=0.3, shadow=0.35)
    cv.shape(rects([(0.09, 0.85, 0.12, 0.92), (0.88, 0.85, 0.91, 0.92), (0.485, 0.85, 0.515, 0.92)]), '#3a4048', bevel=0.004,
             shadow=0.3)
    cv.shape(rect(0.07, 0.275, 0.93, 0.30), cylf('#b8c2cc', 0, 0.2875, 0.0125, ang=0.0), bevel=0, shadow=0.3, grad=0)
    cols = ['#f6aecb', '#e2aeee', '#c2b6f4', '#ace8d2', '#86d49a']
    for i, c in enumerate(cols):
        x0 = 0.105 + i * 0.16
        w = 0.135
        xc = x0 + w / 2
        cv.shape(rect(xc - 0.008, 0.30, xc + 0.008, 0.37), '#9aa4ae', bevel=0.003, shadow=0.15)
        glass = rrect(x0, 0.38, x0 + w, 0.80, 0.02)
        cv.shape(glass, '#56626e', bevel=0.008, gloss=0.2, shadow=0.35)
        liq = rrect(x0 + 0.012, 0.48, x0 + w - 0.012, 0.788, 0.012)
        cv.shape(liq, vgrad(lighten(c, 0.25), darken(c, 0.12), 0.48, 0.79), bevel=0.02, depth=0.6, gloss=0.3, shadow=0,
                 outline=0.3, grad=0)
        cv.add('#ffffff', rect(x0 + 0.012, 0.478, x0 + w - 0.012, 0.49) * 0.45)
        cv.add('#ffffff', rect(x0 + 0.02, 0.40, x0 + 0.032, 0.77, soft=1.5) * 0.4)
        cv.shape(rect(x0 - 0.008, 0.36, x0 + w + 0.008, 0.395), '#a8b2bc', bevel=0.006, gloss=0.5, shadow=0.2)
        cv.mul(rect(xc - 0.004, 0.395, xc + 0.004, 0.70), 0.4)
    return fin(cv, 'steel')


# ============================================================== 22. Bayan Obo Mines (World Wonder)
def hz_bayan_obo():
    cv = Canvas(72722)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#cdb878', '#efdfac', 0.0, 0.25))
        K.land(cv, '#a8865a', 0.25, haze_col='#efdfac', haze=0.5, rough=0.3)
        pit(cv, 0.50, 0.53, 0.41, 0.24, 5, 0.09, bench='#dcb070', wall='#8a4426', bw=0.03)
        haul_truck(cv, 0.68, 0.875, 0.32, -1)
    else:
        hz = 0.37
        cv.fill(vgrad('#c6b07a', '#ecdcae', 0.0, hz))
        cv.add('#fff4d0', np.clip(1 - np.sqrt((XN - 0.8) ** 2 + (YN - 0.18) ** 2) / 0.5, 0, 1) ** 2 * 0.4)
        K.land(cv, '#b09468', hz, haze_col='#ecdcae', haze=0.5, rough=0.25)
        cv.shape(ell(1.02, hz + 0.035, 0.32, 0.03), vgrad('#a8bcae', '#7e9888', hz + 0.005, hz + 0.065), bevel=0, shadow=0,
                 outline=0.25)
        cv.over('#ecdcae', band(hz, hz + 0.08) * 0.3)
        for (x, h) in ((-0.21, 0.13), (-0.17, 0.16), (-0.12, 0.11), (-0.06, 0.14)):
            K.puff(cv, x + 0.01, hz - h - 0.02, 0.025, n=5, col='#c8bea8', drift=(0.03, -0.02), a=0.7)
            cv.shape(rect(x - 0.008, hz - h, x + 0.008, hz + 0.02), '#7a6e62', bevel=0, shadow=0, outline=0.3, ow=0.002)
        cv.shape(rects([(-0.24, hz - 0.03, -0.02, hz + 0.02), (-0.16, hz - 0.05, -0.09, hz + 0.02)]), '#8a7e70', bevel=0,
                 shadow=0, outline=0.3, ow=0.002)
        hill = poly([(XMIN - 0.1, 0.62), (-0.05, 0.47), (0.25, 0.36), (0.55, 0.335), (0.85, 0.37), (1.05, 0.44),
                     (XMAX + 0.1, 0.52), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)], soft=1.5)
        hc = vgrad('#9a7448', '#6e5034', 0.33, 1.0) * (0.85 + 0.3 * noise(rng, 16, 3))[..., None]
        cv.over(np.clip(hc, 0, 1), hill)
        at = pit(cv, 0.50, 0.66, 0.66, 0.28, 8, 0.12, bw=0.018)
        road = []
        for i in range(60):
            t = i / 59.0
            road.append(at(t * 7.2, 15 + t * 330))
        rm = line(road, 0.006)
        cv.over('#e0c890', rm * 0.75)
        for (lev, deg, d) in ((0.5, 40, -1), (1.5, 125, 1), (2.6, 70, -1), (3.6, 150, 1), (5.0, 50, -1), (1.2, 255, 1)):
            x, y = at(lev, deg)
            haul_truck(cv, x, y + 0.006, 0.045 if deg < 180 else 0.03, d)
    return fin(cv, 'gold', 'gold')


# ============================================================== 23. Catom Foundry (Transhuman building)
def hz_catom_foundry():
    cv = Canvas(72723)
    rng = cv.rng
    field(cv, '#33383f', '#111316', hot='#3e5e80', cy=0.45, k=0.45)
    cv.shape(union(rect(0.17, 0.80, 0.83, 0.88), ell(0.5, 0.88, 0.33, 0.04)), cylf('#5a626c', 0.5, 0, 0.33), bevel=0,
             shadow=0.4, grad=0)
    cv.shape(ell(0.5, 0.80, 0.33, 0.055), '#6a747e', bevel=0.01, gloss=0.4, shadow=0)
    gr = ring(0.5, 0.80, 0.29, 0.045, 0.008)
    cv.glow(gr, '#6fc4ff', 0.02, 0.9)
    cv.add('#bfe8ff', gr * 0.8)
    cx = 0.58
    cup = union(poly([(cx - 0.19, 0.24), (cx + 0.19, 0.24), (cx + 0.17, 0.38), (cx + 0.10, 0.50), (cx - 0.10, 0.50),
                      (cx - 0.17, 0.38)]), rect(cx - 0.03, 0.48, cx + 0.03, 0.72), ell(cx, 0.75, 0.13, 0.035))
    cv.glow(cup, '#5ab0ff', 0.06, 0.35)
    sp, r = 0.046, 0.0185
    pts = []
    y = 0.255
    row = 0
    while y < 0.78:
        off = sp * 0.5 * (row % 2)
        x = cx - 0.22 + off
        while x < cx + 0.22:
            iy, ix = int(y * (U - 1)), int(X0 + x * (U - 1))
            if cup[iy, ix] > 0.5:
                if not (y < 0.33 and x > cx - 0.05 and rng.random() < 0.55):
                    pts.append((x, y, r))
            x += sp
        y += sp * 0.866
        row += 1
    bm = balls(cv, pts, '#dfe6ee', gloss=0.75, shadow=0.25)
    cv.mul(bm * np.clip((XN - cx + 0.02) / 0.2, 0, 1) ** 1.4, 0.45)
    heap = []
    for k, (n_, yy) in enumerate(((5, 0.775), (4, 0.735), (3, 0.695), (2, 0.655), (1, 0.615))):
        for j in range(n_):
            heap.append((0.27 + (j - (n_ - 1) / 2.0) * sp, yy, r))
    balls(cv, heap, '#cdd6e0', gloss=0.7)
    path = bez((0.28, 0.585), (0.10, 0.20), (0.50, 0.21), n=30)
    fly = []
    for k, t in enumerate(np.linspace(0.06, 0.95, 9)):
        x, y = path[int(t * 30)]
        fly.append((x, y, r * (0.75 + 0.25 * t)))
    cv.add('#7fc8ff', blur(line(path[2:29], 0.012), 0.008) * 0.45)
    balls(cv, fly, '#eef4fa', gloss=0.8, shadow=0, glowc='#8fd0ff', gk=0.6)
    return fin(cv, 'steel')


ICONS = {
    'hz_tech_charcoal_burning': hz_tech_charcoal_burning,
    'hz_tech_glazing': hz_tech_glazing,
    'hz_tech_blast_furnace': hz_tech_blast_furnace,
    'hz_tech_coke_smelting': hz_tech_coke_smelting,
    'hz_tech_vulcanization': hz_tech_vulcanization,
    'hz_tech_aluminum_smelting': hz_tech_aluminum_smelting,
    'hz_tech_rare_earth_processing': hz_tech_rare_earth_processing,
    'hz_tech_programmable_matter': hz_tech_programmable_matter,
    'hz_coppice_wood': hz_coppice_wood,
    'hz_faience_workshop': hz_faience_workshop,
    'hz_jingdezhen_kilns': hz_jingdezhen_kilns,
    'hz_water_blown_furnace': hz_water_blown_furnace,
    'hz_finery_forge': hz_finery_forge,
    'hz_iron_lion_of_cangzhou': hz_iron_lion_of_cangzhou,
    'hz_coke_ovens': hz_coke_ovens,
    'hz_iron_bridge': hz_iron_bridge,
    'hz_freiberg_mining_academy': hz_freiberg_mining_academy,
    'hz_rubber_goods_works': hz_rubber_goods_works,
    'hz_electrolytic_refinery': hz_electrolytic_refinery,
    'hz_alumina_refinery': hz_alumina_refinery,
    'hz_rare_earth_separation_plant': hz_rare_earth_separation_plant,
    'hz_bayan_obo': hz_bayan_obo,
    'hz_catom_foundry': hz_catom_foundry,
}

SPLASH_IDS = ['hz_jingdezhen_kilns', 'hz_iron_lion_of_cangzhou', 'hz_iron_bridge', 'hz_freiberg_mining_academy',
              'hz_bayan_obo']

if __name__ == '__main__':
    from sheet import run
    keys = None
    if MODE == 'splash' and len(sys.argv) <= 1:
        keys = SPLASH_IDS
    run('icons_r7_tg', 'r7_tg_' + MODE, keys=keys, procs=3 if MODE == 'splash' else 6, cols=8)
