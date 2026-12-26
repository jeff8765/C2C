"""Horizons round 7 "Tapestry", batch TE - the thread "the Engine" (power and energy): painter TE.

7 technology emblems (fin(cv, 'azure'), no badge), 9 ordinary buildings, 4 World Wonders and 1 National Wonder
(icon + splash from ONE scene function). From Newcomen's beam to the power satellite: soot and brass, copper and
glass jars, iron dynamos, porcelain and steel, white battery halls, the lit cavern in the Welsh mountain.

    python icons_r7_te.py [ids]                      -> 64 px icons
    PAINT_MODE=splash python icons_r7_te.py [ids]    -> 720 x 480 wonder splashes
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, fig, bez, lattice
from icons_r6_outbound import human, bowl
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
    """Colour field of a cylinder whose axis points at screen angle ang (degrees CCW from +x; 90 = upright),
    radius r: lit from the upper left, with a soft specular stripe."""
    a = math.radians(ang)
    nx, ny = math.sin(a), math.cos(a)
    t = np.clip(((XN - cx) * nx + (YN - cy) * ny) / max(r, 1e-4), -1, 1)
    lam = np.clip(np.cos((t + 0.3) * 1.25), 0, 1)
    shade = amb + (1 - amb) * lam
    out = C(col) * shade[..., None]
    out = out + spec * (np.clip(1 - np.abs(t + 0.45) / 0.14, 0, 1) ** 2)[..., None]
    return np.clip(out, 0, 1)


def sector(cx, cy, r0, r1, a0, a1, n=28):
    """Ring sector mask; angles in degrees clockwise on screen from +x."""
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + r1 * math.cos(a), cy + r1 * math.sin(a)))
    for i in range(n, -1, -1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + r0 * math.cos(a), cy + r0 * math.sin(a)))
    return poly(pts)


def brickwork(cv, m, x0, x1, y0, y1, dy=None, bw=None, k=0.28):
    """Mortar courses and staggered joints, darkening inside mask m."""
    dy = dy or mw(0.045, 0.018)
    bw = bw or dy * 2.2
    lw = mw(0.008, 0.0024)
    rs = []
    for i, y in enumerate(np.arange(y0, y1, dy)):
        rs.append((x0, y, x1, y + lw))
        off = (bw / 2) * (i % 2)
        for x in np.arange(x0 - off, x1, bw):
            rs.append((x, y, x + lw, y + dy))
    cv.mul(rects(rs) * m, k)


def stonework(cv, m, x0, x1, y0, y1, dy, bw, k=0.22, lw=None):
    """Ashlar courses (larger blocks than brickwork)."""
    lw = lw or mw(0.008, 0.0028)
    rs = []
    for i, y in enumerate(np.arange(y0, y1, dy)):
        rs.append((x0, y, x1, y + lw))
        off = (bw / 2) * (i % 2)
        for x in np.arange(x0 - off, x1, bw):
            rs.append((x, y, x + lw, y + dy))
    cv.mul(rects(rs) * m, k)


def ray(cv, p0, p1, col, w, k=0.9, fade=0.7):
    """A thin glowing beam from p0 to p1, fading towards p1."""
    m = line([p0, p1], w, soft=1.2)
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    t = np.clip(((XN - p0[0]) * (p1[0] - p0[0]) + (YN - p0[1]) * (p1[1] - p0[1])) / (L * L), 0, 1)
    f = 1 - fade * t
    cv.glow(m * f, col, w * 2.2, 0.8)
    cv.add(lighten(col, 0.45), m * f * k)


def blade_poly(hx, hy, ang, L, w0, w1):
    """Tapering blade from the hub (hx, hy) at screen angle ang (deg clockwise from +x)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    return poly([(hx + nx * w0, hy + ny * w0), (hx + ux * L + nx * w1, hy + uy * L + ny * w1),
                 (hx + ux * L * 1.02, hy + uy * L * 1.02),
                 (hx + ux * L - nx * w1 * 0.4, hy + uy * L - ny * w1 * 0.4), (hx - nx * w0 * 0.6, hy - ny * w0 * 0.6)])


def turbine(cv, cx, base, h, col='#f2f4f6', spin=0.0, lw=None):
    """Three-bladed wind turbine; h = hub height."""
    hy = base - h
    tw0, tw1 = h * 0.045, h * 0.02
    cv.shape(poly([(cx - tw0, base), (cx - tw1, hy), (cx + tw1, hy), (cx + tw0, base)]), col, bevel=0, shadow=0.15,
             outline=0.4, ow=lw or mw(0.006, 0.003), grad=0.1)
    L = h * 0.55
    bm = Z()
    for k in range(3):
        bm = union(bm, blade_poly(cx, hy, -90 + spin + 120 * k, L, h * 0.045, h * 0.018))
    cv.shape(bm, col, bevel=0, shadow=0.12, outline=0.45, ow=lw or mw(0.006, 0.003), grad=0)
    cv.shape(rrect(cx - h * 0.02, hy - h * 0.04, cx + h * 0.11, hy + h * 0.035, h * 0.02), darken(col, 0.06), bevel=0,
             shadow=0, outline=0.4, ow=lw or mw(0.005, 0.0025))
    cv.shape(ell(cx, hy, h * 0.04), lighten(col, 0.1), bevel=0, shadow=0, outline=0.4, ow=lw or mw(0.005, 0.0025))


def gent(cv, cx, base, s, d=1, col='#25222b', skin='#d8a882', rim='#ffc878', rimdir=1, stride=0.22, arm=12, arm2=-12):
    """A Victorian gentleman: frock coat and top hat, mostly silhouette, rim-lit by lamplight."""
    m, hand, (hx, hy), hr = fig(cx, base, s, d, arm, arm2, stride)
    coat = poly([(cx - s * 0.135, base - s * 0.74), (cx + s * 0.135, base - s * 0.74), (cx + s * 0.18, base - s * 0.30),
                 (cx - s * 0.18, base - s * 0.30)])
    hat = union(rect(hx - hr * 0.78, hy - hr * 2.7, hx + hr * 0.78, hy - hr * 0.6),
                rect(hx - hr * 1.3, hy - hr * 0.9, hx + hr * 1.3, hy - hr * 0.55))
    allm = union(m, coat, hat)
    cv.shape(allm, col, bevel=max(0.003, s * 0.03), shadow=0.25, outline=0.5, gloss=0.1, ow=mw(0.006, 0.003))
    cv.over(skin, ell(hx + d * hr * 0.25, hy + hr * 0.1, hr * 0.62, hr * 0.8) * 0.9)
    cv.add(rim, np.clip(allm - shift(allm, rimdir * s * 0.03, s * 0.01), 0, 1) * 0.65)
    return allm


def lady(cv, cx, base, s, d=1, col='#4a2a3a', shawl='#7a5a6a', skin='#e2b08e', rim='#ffc878', rimdir=1):
    """A Victorian lady: bell skirt, shawl and bonnet, rim-lit by lamplight."""
    hr = s * 0.085
    hx, hy = cx, base - s * 0.9
    body = poly([(cx - s * 0.10, base - s * 0.78), (cx + s * 0.10, base - s * 0.78), (cx + s * 0.08, base - s * 0.55),
                 (cx - s * 0.08, base - s * 0.55)])
    skirt_pts = []
    for i in range(13):
        t = i / 12.0
        y = base - s * 0.56 + s * 0.56 * t
        w = s * (0.08 + 0.24 * (t ** 0.7))
        skirt_pts.append((cx + w, y))
    skirt = poly(skirt_pts + [(2 * cx - x, y) for (x, y) in skirt_pts[::-1]])
    sh = poly([(cx - s * 0.15, base - s * 0.74), (cx + s * 0.15, base - s * 0.74), (cx + s * 0.13, base - s * 0.54),
               (cx, base - s * 0.48), (cx - s * 0.13, base - s * 0.54)])
    bonnet = ell(hx - d * hr * 0.25, hy - hr * 0.1, hr * 1.25, hr * 1.2)
    allm = union(body, skirt, sh, bonnet, rect(cx - s * 0.025, base - s * 0.84, cx + s * 0.025, base - s * 0.76))
    cv.shape(allm, col, bevel=max(0.003, s * 0.03), shadow=0.25, outline=0.5, gloss=0.1, ow=mw(0.006, 0.003))
    cv.shape(sh, shawl, bevel=max(0.002, s * 0.02), shadow=0, outline=0.3, ow=mw(0.004, 0.002))
    cv.over(skin, ell(hx + d * hr * 0.4, hy + hr * 0.15, hr * 0.55, hr * 0.7) * 0.9)
    cv.add(rim, np.clip(allm - shift(allm, rimdir * s * 0.03, s * 0.01), 0, 1) * 0.65)
    return allm


def drum_gen(cv, cx, base, rx, h, col='#1f4a38', brass='#d9b055', k=0.3):
    """An 1890s umbrella-type generator: a squat round drum with a brass-railed walkway round its top."""
    ry = rx * k
    top = base - h
    body = union(rect(cx - rx, top, cx + rx, base), ell(cx, base, rx, ry))
    cv.shape(body, cylf(col, cx, 0, rx, 90, spec=0.18, amb=0.45), bevel=0, shadow=0.35, outline=0.6, grad=0,
             ow=mw(0.008, 0.003), sh_off=(0.02, 0.012), sh_blur=0.03)
    # vertical ribs and a brass band round the base
    rib = Z()
    for i in range(1, 12):
        u = -1 + 2 * i / 12.0
        x = cx + rx * math.sin(u * math.pi / 2)
        rib = union(rib, rect(x - mw(0.004, 0.0015), top + h * 0.12, x + mw(0.004, 0.0015), base))
    cv.mul(rib * body, 0.35)
    bandm = inter(body, union(rect(cx - rx, base - h * 0.16, cx + rx, base - h * 0.06), ell(cx, base - h * 0.06, rx, ry))) * \
        (1 - ell(cx, base - h * 0.16, rx, ry))
    cv.over(cylf(brass, cx, 0, rx, 90, spec=0.4), bandm * 0.9)
    # top deck
    cv.shape(ell(cx, top, rx, ry), lighten(col, 0.12), bevel=0, shadow=0, outline=0.5, ow=mw(0.006, 0.0025), grad=0)
    cv.shape(ell(cx, top - h * 0.02, rx * 0.36, ry * 0.36), '#2a2c30', bevel=0, shadow=0, outline=0.4, ow=mw(0.005, 0.002))
    hub = union(rect(cx - rx * 0.2, top - h * 0.32, cx + rx * 0.2, top), ell(cx, top, rx * 0.2, ry * 0.2))
    cv.shape(hub, cylf('#3a3e44', cx, 0, rx * 0.2, 90), bevel=0, shadow=0.2, outline=0.5, grad=0, ow=mw(0.005, 0.002))
    cv.shape(ell(cx, top - h * 0.32, rx * 0.2, ry * 0.2), brass, bevel=0, shadow=0, outline=0.4, ow=mw(0.004, 0.002))
    # railing: posts and a rail ellipse
    rh = h * 0.22
    lw = mw(0.009, max(0.0018, rx * 0.022))
    rail = ring(cx, top - rh, rx * 0.97, ry * 0.97, lw)
    posts = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        px_, py_ = cx + rx * 0.97 * math.cos(a), top + ry * 0.97 * math.sin(a)
        posts.append(((px_, py_), (px_, py_ - rh)))
    pm = lines(posts, lw)
    front = (YN > top)
    cv.shape(np.clip(union(rail, pm) * (1 - front) * 1.0, 0, 1), darken(brass, 0.2), bevel=0, shadow=0, outline=0.35,
             ow=mw(0.004, 0.0015), grad=0)
    cv.shape(np.clip(union(rail, pm) * front, 0, 1), brass, bevel=0, shadow=0.15, outline=0.4, ow=mw(0.004, 0.0015), grad=0)
    return body


# ============================================================== 1. Atmospheric Engine (tech, Renaissance)
def hz_tech_atmospheric_engine():
    cv = Canvas(71301)
    K.parchment(cv, '#dcc59a')
    soot, brass = '#2b2622', '#d8a83c'
    px, py, r, tilt = 0.53, 0.36, 0.31, 8.0
    # ground line
    cv.shape(rect(0.07, 0.875, 0.93, 0.925), '#5a4c3c', bevel=0.01, shadow=0.15)
    # the lever wall under the pivot
    wallm = poly([(0.455, 0.885), (0.475, 0.40), (0.585, 0.40), (0.605, 0.885)])
    cv.shape(wallm, '#9a9182', bevel=0.02)
    stonework(cv, wallm, 0.44, 0.62, 0.43, 0.89, 0.075, 0.07, k=0.3)
    # steam cylinder on its boiler (left)
    xc = px - r
    cv.shape(ell(xc, 0.865, 0.12, 0.07) * band(-1, 0.876), '#5a3c2a', bevel=0.025, gloss=0.2)
    cv.glow(ell(xc, 0.87, 0.05, 0.015), '#ff8a2a', 0.03, 0.8)
    cyl = rect(xc - 0.075, 0.56, xc + 0.075, 0.80)
    cv.shape(cyl, cylf(brass, xc, 0, 0.075, 90, spec=0.45), bevel=0.012, gloss=0.4, grad=0)
    cv.shape(rect(xc - 0.09, 0.545, xc + 0.09, 0.575), darken(brass, 0.15), bevel=0.01, shadow=0.15)
    cv.shape(rect(xc - 0.085, 0.76, xc + 0.085, 0.785), darken(brass, 0.2), bevel=0.008, shadow=0)
    K.puff(cv, xc - 0.07, 0.50, 0.05, n=3, col='#ffffff', drift=(-0.008, -0.045), a=0.9)
    # piston chain (left) and pump rod (right)
    lw = mw(0.02, 0.008)
    cv.shape(lines([((xc, py + 0.01), (xc, 0.55))], lw), soot, bevel=0, shadow=0.2, outline=0.4)
    xr = px + r
    cv.shape(lines([((xr, py - 0.03), (xr, 0.50))], lw), soot, bevel=0, shadow=0.2, outline=0.4)
    cv.shape(rect(xr - 0.018, 0.48, xr + 0.018, 0.88), '#6a4a2c', bevel=0.008, shadow=0.25)
    cv.shape(ell(xr, 0.885, 0.065, 0.018), '#1a1612', bevel=0, shadow=0, outline=0.3)
    # the rocking beam with its two arch heads
    beam = rot(rrect(px - r + 0.05, py - 0.04, px + r - 0.05, py + 0.04, 0.01), tilt, px, py)
    al, ar = 180 - tilt, 360 - tilt
    heads = union(sector(px, py, r - 0.10, r + 0.014, al - 24, al + 24), sector(px, py, r - 0.10, r + 0.014, ar - 24, ar + 24))
    cv.shape(union(beam, heads), soot, bevel=0.02, gloss=0.25, shadow=0.35)
    straps = Z()
    for u in (-0.17, -0.06, 0.06, 0.17):
        straps = union(straps, rect(px + u - 0.008, py - 0.04, px + u + 0.008, py + 0.04))
    cv.add('#8a7a66', rot(straps, tilt, px, py) * beam * 0.5)
    # pivot bearing on the wall
    cv.shape(rect(px - 0.045, py + 0.025, px + 0.045, 0.415), '#4a4038', bevel=0.008, shadow=0.15)
    cv.shape(ell(px, py, 0.022), brass, bevel=0.01, gloss=0.6, shadow=0)
    return fin(cv, 'azure')


# ============================================================== 2. Voltaic Pile (tech, Industrial)
def hz_tech_voltaic_pile():
    cv = Canvas(71302)
    field(cv, '#1c263c', '#0b101c', hot='#4a6a9a', cy=0.5, k=0.55)
    cx = 0.42
    rx, ry, th = 0.15, 0.038, 0.042
    wood = '#7a4a2a'
    # wooden base
    base = union(rect(cx - 0.25, 0.815, cx + 0.25, 0.865), ell(cx, 0.865, 0.25, 0.05))
    cv.shape(base, wood, bevel=0.012, shadow=0.35)
    cv.shape(ell(cx, 0.815, 0.25, 0.05), lighten(wood, 0.15), bevel=0.01, shadow=0, outline=0.4)
    # glass rods (back one first)
    def rod(x, y0, y1):
        m = rect(x - 0.013, y0, x + 0.013, y1)
        cv.over('#bfe4f0', m * 0.45)
        cv.over('#2a4050', np.clip(m - rect(x - 0.008, y0, x + 0.008, y1), 0, 1) * 0.5)
        cv.add('#ffffff', rect(x - 0.008, y0 + 0.01, x - 0.003, y1 - 0.01) * 0.7)
    rod(cx + 0.03, 0.29, 0.62)
    # the pile: copper and zinc discs, bottom up
    cols = ['#c86a3c', '#a7afb8']
    n = 11
    for i in range(n):
        y = 0.80 - i * th
        side = union(rect(cx - rx, y - th, cx + rx, y), ell(cx, y, rx, ry))
        cv.shape(side, cylf(cols[i % 2], cx, 0, rx, 90, spec=0.35), bevel=0, shadow=0.2 if i == 0 else 0, outline=0.55,
                 ow=mw(0.008, 0.003), grad=0)
    ytop = 0.80 - n * th
    cv.shape(ell(cx, ytop, rx, ry), lighten(cols[(n - 1) % 2], 0.2), bevel=0, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
    # front rods and the top plate
    rod(cx - 0.19, 0.29, 0.82)
    rod(cx + 0.19, 0.29, 0.82)
    tp = union(rect(cx - 0.23, ytop - 0.055, cx + 0.23, ytop - 0.03), ell(cx, ytop - 0.03, 0.23, 0.045))
    cv.shape(tp, wood, bevel=0.01, shadow=0.25)
    cv.shape(ell(cx, ytop - 0.055, 0.23, 0.045), lighten(wood, 0.15), bevel=0.008, shadow=0, outline=0.4)
    for x in (cx - 0.19, cx + 0.19):
        cv.shape(ell(x, ytop - 0.07, 0.022, 0.016), '#d6a640', bevel=0.008, gloss=0.6, shadow=0)
    # wires to a spark gap on the right
    cw = mw(0.02, 0.008)
    w1 = bez((cx + 0.06, ytop - 0.06), (0.86, 0.12), (0.82, 0.44))
    w2 = bez((cx + rx - 0.01, 0.775), (0.92, 0.78), (0.82, 0.54))
    cv.shape(union(line(w1, cw), line(w2, cw)), '#e08a40', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.5)
    for (x, y) in ((0.82, 0.44), (0.82, 0.54)):
        cv.shape(ell(x, y, 0.022), '#d6a640', bevel=0.01, gloss=0.7, shadow=0)
    sp = line([(0.82, 0.46), (0.80, 0.48), (0.84, 0.50), (0.82, 0.52)], mw(0.014, 0.005))
    cv.glow(ell(0.82, 0.49, 0.03), '#9fd8ff', 0.05, 1.0)
    cv.add('#ffffff', sp)
    return fin(cv, 'azure')


# ============================================================== 3. Electromagnetism (tech)
def hz_tech_electromagnetism():
    cv = Canvas(71303)
    field(cv, '#17223e', '#090d1c', hot='#3a5a8a', cy=0.45, k=0.6)
    cx, ay = 0.5, 0.40
    # field lines behind the magnet
    fw = mw(0.013, 0.005)
    fl = union(arc(cx, 0.715, 0.27, 0.09, 0, 180, fw), arc(cx, 0.715, 0.35, 0.16, 0, 180, fw),
               arc(cx, 0.715, 0.43, 0.22, 0, 180, fw), arc(cx, 0.70, 0.40, 0.56, 180, 360, fw),
               arc(cx, 0.70, 0.45, 0.62, 180, 360, fw))
    cv.glow(fl, '#7fc8ff', 0.012, 0.5)
    cv.over('#bfe6ff', fl * 0.75)
    # the horseshoe magnet
    outer = union(ell(cx, ay, 0.27) * band(-1, ay + 0.002), rect(cx - 0.27, ay, cx + 0.27, 0.74))
    inner = union(ell(cx, ay, 0.12) * band(-1, ay + 0.002), rect(cx - 0.12, ay, cx + 0.12, 0.80))
    U_ = sub(outer, inner)
    cv.shape(U_, '#d2342c', bevel=0.04, gloss=0.5, depth=1.3)
    tips = U_ * band(0.62, 0.80)
    cv.shape(tips, '#dfe5ec', bevel=0.03, gloss=0.6, shadow=0, outline=0.5)
    cv.mul(U_ * band(0.615, 0.625), 0.5)
    # the copper coil wedged between the poles
    coil = rrect(cx - 0.135, 0.625, cx + 0.135, 0.755, 0.025)
    cv.shape(coil, cylf('#d77a3a', 0, 0.69, 0.065, 0, spec=0.45), bevel=0.012, gloss=0.4, shadow=0.3, grad=0)
    st = rects([(x, 0.62, x + mw(0.008, 0.003), 0.76) for x in np.arange(cx - 0.12, cx + 0.13, 0.03)])
    cv.mul(st * coil, 0.45)
    # two leads
    cv.shape(lines([((cx - 0.06, 0.75), (cx - 0.08, 0.88)), ((cx + 0.06, 0.75), (cx + 0.08, 0.88))], mw(0.016, 0.006)),
             '#d77a3a', bevel=0, shadow=0.2, outline=0.45)
    return fin(cv, 'azure')


# ============================================================== 4. Alternating Current (tech)
def hz_tech_alternating_current():
    cv = Canvas(71304)
    field(cv, '#161b2e', '#080b16', hot='#34415f', k=0.55)
    iron = '#5c626c'
    core = sub(rect(0.23, 0.22, 0.77, 0.80), rect(0.37, 0.36, 0.63, 0.66))
    cv.shape(core, iron, bevel=0.025, gloss=0.3)
    lam = rects([(0.2, y, 0.8, y + mw(0.006, 0.002)) for y in np.arange(0.24, 0.80, 0.035)])
    cv.mul(lam * core, 0.25)
    # coils on the two legs: copper and silver
    for (x0, x1, col) in ((0.18, 0.42, '#d77a3a'), (0.58, 0.82, '#c9d2dc')):
        m = rrect(x0, 0.31, x1, 0.71, 0.03)
        cv.shape(m, cylf(col, (x0 + x1) / 2, 0, (x1 - x0) / 2, 90, spec=0.45), bevel=0.012, gloss=0.4, shadow=0.35, grad=0)
        st = rects([(x0, y, x1, y + mw(0.008, 0.003)) for y in np.arange(0.33, 0.71, 0.034)])
        cv.mul(st * m, 0.4)
    # the sine wave
    pts = []
    for i in range(121):
        t = i / 120.0
        x = 0.08 + 0.84 * t
        pts.append((x, 0.51 - 0.16 * math.sin(t * 2 * math.pi * 1.5)))
    wm = line(pts, mw(0.036, 0.014))
    cv.glow(wm, '#ffcc30', 0.03, 0.9)
    cv.shape(wm, '#ffe04a', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.5)
    return fin(cv, 'azure')


# ============================================================== 5. Lithium-Ion Batteries (tech)
def hz_tech_lithium_ion_batteries():
    cv = Canvas(71305)
    field(cv, '#1d2242', '#0a0c1a', hot='#4a508a', k=0.55)
    cx, cy, ang = 0.50, 0.52, 32
    L, r = 0.70, 0.15
    cv.mul(blur(rot(ell(cx + 0.03, cy + 0.06, L * 0.5, r * 0.9), ang, cx, cy), 0.03), 0.5)
    body = rot(rrect(cx - L / 2, cy - r, cx + L / 2 - 0.10, cy + r, 0.035), ang, cx, cy)
    cap = rot(rrect(cx + L / 2 - 0.115, cy - r, cx + L / 2, cy + r, 0.035), ang, cx, cy)
    nub = rot(rrect(cx + L / 2 - 0.01, cy - 0.06, cx + L / 2 + 0.04, cy + 0.06, 0.015), ang, cx, cy)
    cv.shape(nub, cylf('#cfd6de', cx, cy, 0.06, ang, spec=0.5), bevel=0.008, gloss=0.5, shadow=0.2, grad=0)
    cv.shape(cap, cylf('#cfd6de', cx, cy, r, ang, spec=0.55), bevel=0.012, gloss=0.5, shadow=0.3, grad=0)
    cv.shape(body, cylf('#2fae4f', cx, cy, r, ang, spec=0.35), bevel=0.012, gloss=0.4, shadow=0.3, grad=0)
    cv.mul(rot(rect(cx - L / 2 + 0.07, cy - r, cx - L / 2 + 0.085, cy + r), ang, cx, cy) * body, 0.4)
    # plus sign near the cap and a lightning bolt in the middle
    px_, py_ = cx + 0.165, cy
    plus = union(rect(px_ - 0.055, py_ - 0.016, px_ + 0.055, py_ + 0.016), rect(px_ - 0.016, py_ - 0.055, px_ + 0.016, py_ + 0.055))
    cv.shape(rot(plus, ang, cx, cy), '#ffffff', bevel=0.008, gloss=0.3, shadow=0.15, outline=0.35)
    bx, by, s = cx - 0.09, cy, 0.11
    bolt = poly([(bx + 0.25 * s, by - 0.95 * s), (bx - 0.35 * s, by + 0.12 * s), (bx + 0.02 * s, by + 0.08 * s),
                 (bx - 0.25 * s, by + 0.95 * s), (bx + 0.38 * s, by - 0.14 * s), (bx + 0.0 * s, by - 0.10 * s)])
    cv.shape(rot(bolt, ang, cx, cy), '#fff2a0', bevel=0.006, gloss=0.4, shadow=0.15, outline=0.4)
    return fin(cv, 'azure')


# ============================================================== 6. Grid Storage (tech)
def hz_tech_grid_storage():
    cv = Canvas(71306)
    field(cv, '#0a1640', '#1f3c78', hot='#2f5aa0', cy=0.3, k=0.3)
    # sun
    sx, sy = 0.77, 0.23
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    cv.add('#ffb83a', np.clip(1 - d / 0.30, 0, 1) ** 2 * 0.7)
    cv.shape(ell(sx, sy, 0.085), '#ffd860', bevel=0.03, gloss=0.4, shadow=0, outline=0.3)
    # low hill
    cv.shape(ell(0.72, 1.02, 0.42, 0.14), '#1f4a3a', bevel=0.02, shadow=0, outline=0.4)
    turbine(cv, 0.72, 0.90, 0.44, spin=18)
    # the battery gauge
    x0, x1, y0, y1 = 0.15, 0.48, 0.21, 0.87
    cv.shape(rect(0.255, 0.155, 0.375, 0.22), '#cfd6de', bevel=0.01, gloss=0.5, shadow=0.3)
    case = rrect(x0, y0, x1, y1, 0.05)
    cv.shape(case, '#d8dee6', bevel=0.02, gloss=0.5, shadow=0.4)
    inner = rrect(x0 + 0.035, y0 + 0.035, x1 - 0.035, y1 - 0.035, 0.025)
    cv.shape(inner, '#0e1a26', bevel=0.012, depth=-1.0, shadow=0, gloss=0, outline=0.3)
    nb, gap = 6, 0.018
    hb = ((y1 - 0.05) - (y0 + 0.05) - gap * (nb - 1)) / nb
    for i in range(nb):
        yb = y1 - 0.05 - i * (hb + gap)
        m = rrect(x0 + 0.05, yb - hb, x1 - 0.05, yb, 0.01)
        if i < 3:
            cv.glow(m, '#3aff6a', 0.025, 0.5)
            cv.shape(m, '#5ff07a', bevel=0.01, gloss=0.5, shadow=0, outline=0.4)
        else:
            cv.shape(m, '#1d3a2c', bevel=0.006, gloss=0.1, shadow=0, outline=0.3)
    return fin(cv, 'azure')


# ============================================================== 7. Orbital Solar Power (tech)
def hz_tech_orbital_solar_power():
    cv = Canvas(71307)
    K.space(cv, '#070b22', neb='#1c2c66', nstars=60)
    # three beams falling from the dish
    cone = poly([(0.44, 0.60), (0.56, 0.60), (0.80, 0.98), (0.20, 0.98)], soft=3)
    cv.add('#ff8a20', cone * np.clip(1.05 - (YN - 0.6) / 0.45, 0, 1) * 0.35)
    for ex in (0.28, 0.50, 0.72):
        ray(cv, (0.50, 0.60), (ex, 0.97), '#ff9a30', mw(0.024, 0.009), 1.0, fade=0.45)
        ray(cv, (0.50, 0.60), (ex, 0.97), '#ffd070', mw(0.008, 0.003), 1.0, fade=0.45)
    # mast between wing and dish
    cv.shape(rect(0.49, 0.33, 0.51, 0.52), '#aab4c0', bevel=0, shadow=0, outline=0.45)
    # the solar wing
    wing = poly([(0.07, 0.28), (0.93, 0.22), (0.93, 0.38), (0.07, 0.44)])
    cv.shape(wing, agrad('#2a50b8', '#0f2266', 40), bevel=0.01, gloss=0.5, shadow=0.3, grad=0)
    gl = []
    for i in range(1, 12):
        t = i / 12.0
        x = 0.07 + 0.86 * t
        ya, yb = 0.28 - 0.06 * t, 0.44 - 0.06 * t
        gl.append(((x, ya), (x, yb)))
    gl.append(((0.07, 0.36), (0.93, 0.30)))
    cv.over('#7fa8ff', lines(gl, mw(0.006, 0.0025)) * wing * 0.7)
    cv.shape(lines([((0.06, 0.36), (0.94, 0.30))], mw(0.016, 0.006)), '#c8d0da', bevel=0, shadow=0, outline=0.4)
    cv.add('#ffffff', poly([(0.18, 0.27), (0.30, 0.262), (0.24, 0.42), (0.12, 0.428)]) * wing * 0.18)
    # the transmitter dish, face down towards Earth
    bowl(cv, 0.50, 0.565, 0.14, k=0.42, ang=0, col='#f2f4f6', back='#8a929c', axis=(0.0, -0.55), feed=True,
         light=(-0.5, 0.5))
    return fin(cv, 'azure')


# ============================================================== 8. Engine House (building, Renaissance)
def hz_engine_house():
    cv = Canvas(71308)
    K.sky(cv, 'day', horizon=0.70, clouds=0.55)
    K.hills(cv, 0.62, '#7c8a6c', 0.04)
    K.land(cv, '#6f8a48', 0.70, haze_col='#bfe0f5', haze=0.3)
    hm = np.clip((noise(cv.rng, 10, 3) - 0.55) * 4, 0, 1) * band(0.70, 1.0)
    cv.over('#7a5a52', hm * 0.45)
    gran = '#8f8c86'
    # chimney: granite below, brick above
    cxm = 0.215
    K.puff(cv, cxm + 0.02, 0.13, 0.045, n=4, col='#d8d6d2', drift=(0.05, -0.012), a=0.75)
    ch = poly([(cxm - 0.04, 0.84), (cxm - 0.026, 0.14), (cxm + 0.026, 0.14), (cxm + 0.04, 0.84)])
    cv.shape(ch, cylf(gran, cxm, 0, 0.035, 90), bevel=0.012, grad=0)
    cv.over(cylf('#a5523a', cxm, 0, 0.03, 90), ch * band(0.12, 0.38))
    cv.shape(rect(cxm - 0.034, 0.135, cxm + 0.034, 0.155), '#5a4a40', bevel=0.004, shadow=0)
    # the engine house: tall, narrow, gabled, roofless
    x0, x1 = 0.355, 0.605
    hx = (x0 + x1) / 2
    house = poly([(x0, 0.86), (x0, 0.30), (hx, 0.17), (x1, 0.30), (x1, 0.86)])
    cv.shape(house, gran, bevel=0.018)
    stonework(cv, house, x0, x1, 0.20, 0.86, mw(0.055, 0.03), mw(0.08, 0.05), k=0.25)
    # empty roof: sky seen through the gable slot and the dark round-topped window
    cv.shape(union(rect(hx - 0.06, 0.40, hx + 0.06, 0.64), ell(hx, 0.40, 0.06)), '#1e1c22', bevel=0.008, depth=-1, shadow=0,
             gloss=0, outline=0.4)
    cv.shape(union(rect(hx - 0.022, 0.24, hx + 0.022, 0.30), ell(hx, 0.24, 0.022)), '#9cc4e8', bevel=0.004, depth=-1,
             shadow=0, gloss=0, outline=0.4)
    cv.shape(rect(x0 + 0.03, 0.76, x0 + 0.09, 0.86), '#1e1c22', bevel=0.004, depth=-1, shadow=0, gloss=0, outline=0.3)
    # the bob: a heavy timber beam out of the upper wall over the shaft
    cv.shape(rect(x1 - 0.02, 0.325, 0.84, 0.37), '#4a3424', bevel=0.012, gloss=0.2, shadow=0.35)
    cv.shape(rect(0.79, 0.37, 0.81, 0.80), '#4a3424', bevel=0.006, shadow=0.25)
    # shaft collar
    cv.shape(rect(0.72, 0.79, 0.88, 0.83), '#7a7470', bevel=0.008, shadow=0.25)
    cv.shape(ell(0.80, 0.80, 0.055, 0.014), '#141210', bevel=0, shadow=0, outline=0.2)
    return fin(cv, 'bronze')


# ============================================================== 9. Dudley Castle Engine (World Wonder)
def hz_dudley_castle_engine():
    cv = Canvas(71309)
    cv.fill(vgrad('#6a727e', '#c9c8bf', 0.0, 0.72))
    n = noise(cv.rng, 4, 4)
    cv.over('#e2e0da', np.clip((n - 0.5) * 2.2, 0, 1) * 0.45 * band(-1, 0.7))
    cv.mul(np.clip((n - 0.62) * 3, 0, 1) * band(-1, 0.5), 0.25)
    # wooded castle hill on the right
    prof = 0.66 - 0.32 * np.exp(-((XN[0, :] - 0.80) / 0.26) ** 2) - 0.08 * np.exp(-((XN[0, :] - 1.2) / 0.3) ** 2)
    tn = noise(cv.rng, 30, 2)[0, :]
    prof = prof - (tn - 0.5) * mw(0.03, 0.02)
    hill = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 1.0)
    cv.over(vgrad('#4a6440', '#26361f', 0.3, 0.8), hill)
    cv.add('#8aa070', hill * np.clip((noise(cv.rng, 22, 3) - 0.55) * 3, 0, 1) * 0.35)
    # ruined towers and curtain wall on the summit
    st = '#9a958a'
    rw = poly([(0.66, 0.40), (0.66, 0.33), (0.70, 0.335), (0.72, 0.31), (0.78, 0.315), (0.80, 0.30), (0.86, 0.31),
               (0.92, 0.30), (0.92, 0.40)])
    cv.shape(rw, st, bevel=0.01, shadow=0.2)
    t1 = poly([(0.68, 0.36), (0.68, 0.19), (0.70, 0.18), (0.715, 0.2), (0.73, 0.175), (0.75, 0.185), (0.75, 0.36)])
    t2 = poly([(0.83, 0.36), (0.83, 0.235), (0.85, 0.22), (0.865, 0.24), (0.885, 0.215), (0.885, 0.36)])
    cv.shape(union(t1, t2), lighten(st, 0.05), bevel=0.012, shadow=0.25)
    cv.over('#2a2826', rects([(0.705, 0.23, 0.716, 0.27), (0.855, 0.26, 0.864, 0.29)]) * 0.9)
    if WIDE:
        cv.shape(poly([(1.02, 0.52), (1.02, 0.45), (1.05, 0.44), (1.07, 0.46), (1.10, 0.435), (1.12, 0.45), (1.12, 0.54)]),
                 st, bevel=0.01, shadow=0.2)
        cv.over(vgrad('#4a6440', '#26361f', 0.3, 0.8), hill * band(0.51, 2.0) * (XN > 0.98))
    # trees on the slope in front of the ruins
    for (x, y, s) in ((0.62, 0.52, 0.09), (0.94, 0.42, 0.08), (0.70, 0.46, 0.07)):
        K.tree(cv, x, y, s * 1.6, 'round', leaf='#3d5a34')
    # foreground ground: coal-dark earth
    K.land(cv, '#4a4036', 0.80, haze_col=None, rough=0.4)
    if WIDE:
        for (x, w, h) in ((-0.14, 0.16, 0.08), (0.03, 0.09, 0.05), (1.14, 0.14, 0.06)):
            cv.shape(ell(x, 0.84, w, h) * band(-1, 0.84), '#24201c', bevel=0.02, gloss=0.3, shadow=0.2)
        for x in (-0.20, -0.06, 1.06, 1.20):
            K.tree(cv, x, 0.80, 0.22, 'round', leaf='#3a5232')
    brick = '#a5503a'
    # boiler house (lower, left) with its smoking chimney
    cxm = 0.165
    K.puff(cv, cxm + 0.03, 0.30, 0.06, n=5, col='#4a4644', drift=(0.055, -0.03), a=0.8)
    chm = poly([(cxm - 0.03, 0.62), (cxm - 0.022, 0.33), (cxm + 0.022, 0.33), (cxm + 0.03, 0.62)])
    cv.shape(chm, cylf(brick, cxm, 0, 0.028, 90), bevel=0.01, grad=0)
    bh = rect(0.10, 0.60, 0.30, 0.86)
    cv.shape(bh, brick, bevel=0.012)
    brickwork(cv, bh, 0.10, 0.30, 0.60, 0.86)
    cv.shape(poly([(0.085, 0.61), (0.31, 0.55), (0.31, 0.61)]), '#3a3434', bevel=0.008, shadow=0.2)
    cv.glow(rect(0.15, 0.76, 0.21, 0.84), '#ff8a2a', 0.02, 0.7)
    cv.shape(rect(0.15, 0.76, 0.21, 0.84), '#ffb050', bevel=0.004, shadow=0, gloss=0.3, outline=0.4)
    # tall engine house
    x0, x1 = 0.29, 0.50
    eh = rect(x0, 0.34, x1, 0.86)
    cv.shape(eh, brick, bevel=0.016)
    brickwork(cv, eh, x0, x1, 0.34, 0.86)
    cv.mul(eh * np.clip(1 - (YN - 0.34) / 0.2, 0, 1), 0.3)
    cv.shape(poly([(x0 - 0.02, 0.345), ((x0 + x1) / 2, 0.255), (x1 + 0.02, 0.345)]), '#3a3434', bevel=0.012, shadow=0.25)
    for (wx, wy) in ((0.34, 0.46), (0.43, 0.46), (0.34, 0.62), (0.43, 0.62)):
        cv.shape(union(rect(wx - 0.022, wy, wx + 0.022, wy + 0.07), ell(wx, wy, 0.022)), '#22201e', bevel=0.004, depth=-1,
                 shadow=0, gloss=0, outline=0.3)
    cv.shape(rect(0.37, 0.76, 0.42, 0.86), '#22201e', bevel=0.004, depth=-1, shadow=0, gloss=0, outline=0.3)
    # the great beam out of the top over the pit shaft, arch head, pump rods
    soot = '#2a2420'
    bx1 = 0.72
    cv.shape(union(rect(0.44, 0.37, bx1, 0.415), sector(0.56, 0.392, 0.11, 0.17, -18, 18)), soot, bevel=0.012, gloss=0.25,
             shadow=0.35)
    cv.shape(rect(0.715, 0.40, 0.735, 0.80), '#5a4028', bevel=0.006, shadow=0.25)
    # pit-head frame and shaft
    cv.shape(lines([((0.65, 0.86), (0.69, 0.70)), ((0.79, 0.86), (0.75, 0.70)), ((0.66, 0.72), (0.78, 0.72))], mw(0.016, 0.007)),
             '#5a4028', bevel=0, shadow=0.25, outline=0.45)
    cv.shape(ell(0.725, 0.865, 0.07, 0.018), '#100e0c', bevel=0, shadow=0, outline=0.2)
    return fin(cv, 'gold', 'gold')


# ============================================================== 10. Electroplating Works (building)
def hz_electroplating_works():
    cv = Canvas(71310)
    cv.fill(vgrad('#4a4034', '#241e18', 0.0, 0.7))
    cv.over(vgrad('#3a2c20', '#20180f', 0.45, 1.0), band(0.45, 1.01))
    cv.add('#ffe6b0', np.clip(1 - np.sqrt((XN - 0.5) ** 2 + (YN - 0.35) ** 2) / 0.6, 0, 1) ** 2 * 0.25)
    # shelf with a bank of glass battery jars
    cv.shape(rect(0.07, 0.395, 0.93, 0.425), '#6a4a2c', bevel=0.008, shadow=0.3)
    jx = [0.16, 0.30, 0.44, 0.58, 0.72, 0.86]
    links = []
    for x in jx:
        m = rect(x - 0.045, 0.255, x + 0.045, 0.398)
        cv.over('#1a2a28', m * 0.6)
        cv.over('#7fd0b0', rect(x - 0.04, 0.30, x + 0.04, 0.395) * 0.55)
        cv.shape(rect(x - 0.03, 0.235, x - 0.015, 0.37), '#a7afb8', bevel=0.003, shadow=0, outline=0.35, ow=mw(0.005, 0.002))
        cv.shape(rect(x + 0.015, 0.235, x + 0.03, 0.37), '#c8703c', bevel=0.003, shadow=0, outline=0.35, ow=mw(0.005, 0.002))
        cv.over('#d8f0f4', np.clip(m - rect(x - 0.037, 0.26, x + 0.037, 0.398), 0, 1) * 0.55)
        cv.add('#ffffff', rect(x - 0.036, 0.27, x - 0.028, 0.385) * 0.45)
        links.append((x + 0.022, 0.235))
    cv.shape(lines([((links[i][0], links[i][1]), ((links[i][0] + links[i + 1][0]) / 2 - 0.03, 0.205), (jx[i + 1] - 0.022, 0.235))
                    for i in range(len(jx) - 1)], mw(0.008, 0.003)), '#d07a3a', bevel=0, shadow=0, outline=0.3)
    # the long plating tank: wooden walls, pale green bath
    surf = poly([(0.12, 0.60), (0.88, 0.60), (0.93, 0.68), (0.07, 0.68)])
    cv.shape(surf, '#a6e6c4', bevel=0, shadow=0, outline=0, grad=0)
    cv.add('#ffffff', np.clip((noise(cv.rng, 30, 2) - 0.6) * 3, 0, 1) * surf * 0.3)
    front = rect(0.06, 0.68, 0.94, 0.90)
    cv.shape(front, '#5a3a22', bevel=0.014, gloss=0.2)
    cv.mul(rects([(0.06, y, 0.94, y + mw(0.007, 0.0025)) for y in (0.735, 0.79, 0.845)]) * front, 0.4)
    cv.shape(sub(surf, poly([(0.135, 0.607), (0.865, 0.607), (0.905, 0.673), (0.095, 0.673)])), '#7a5232', bevel=0.004, shadow=0,
             outline=0.4)
    # copper rod across the tank on two posts
    cv.shape(rects([(0.11, 0.465, 0.13, 0.64), (0.87, 0.465, 0.89, 0.64)]), '#6a4a2c', bevel=0.004, shadow=0.2)
    cv.shape(rrect(0.09, 0.455, 0.91, 0.48, 0.01), cylf('#d27a3c', 0, 0.4675, 0.0125, 0, spec=0.5), bevel=0.006, gloss=0.6,
             shadow=0.3, grad=0)
    silver = '#e6ecf2'
    ww = mw(0.006, 0.0022)
    # spoons
    for x in (0.22, 0.31, 0.68, 0.77):
        cv.shape(line([(x, 0.48), (x, 0.515)], ww), '#9aa0a6', bevel=0, shadow=0, outline=0.2)
        sm = union(line([(x, 0.515), (x, 0.60)], mw(0.014, 0.006)), ell(x, 0.625, 0.022, 0.036))
        cv.shape(sm, silver, bevel=0.008, gloss=0.8, shadow=0.25, outline=0.5, ow=mw(0.006, 0.0025))
    # the teapot
    tx, ty = 0.495, 0.585
    cv.shape(line([(tx, 0.48), (tx, 0.52)], ww), '#9aa0a6', bevel=0, shadow=0, outline=0.2)
    pot = union(ell(tx, ty, 0.085, 0.062), ell(tx, ty - 0.055, 0.04, 0.02) * band(-1, ty - 0.05),
                poly([(tx + 0.06, ty), (tx + 0.14, ty - 0.07), (tx + 0.155, ty - 0.065), (tx + 0.085, ty + 0.03)]),
                ring(tx - 0.09, ty - 0.005, 0.035, 0.04, mw(0.016, 0.007)), ell(tx, ty - 0.075, 0.014))
    cv.shape(pot, silver, bevel=0.02, gloss=0.9, shadow=0.3, outline=0.55)
    # the part under the bath is tinted green
    cv.over('#7fd8a8', surf * band(0.635, 1.0) * 0.35)
    cv.add('#c8ffe0', blur(surf, 0.02) * 0.08)
    return fin(cv, 'steel')


# ============================================================== 11. Royal Institution (World Wonder)
def hz_royal_institution():
    cv = Canvas(71311)
    cv.fill(vgrad('#0e1838', '#3a4c82', 0.0, 0.3))
    K.stars(cv, 12, region=lambda x, y: y < 0.1)
    stone = '#d9d0bc'
    L0, L1 = XMIN - 0.05, XMAX + 0.05
    # parapet and cornice
    cv.shape(rect(L0, 0.115, L1, 0.15), lighten(stone, 0.05), bevel=0.008, shadow=0.2)
    bal = rects([(x, 0.085, x + 0.012, 0.118) for x in np.arange(L0, L1, 0.03)])
    cv.shape(union(bal, rect(L0, 0.075, L1, 0.088)), stone, bevel=0.003, shadow=0.15, outline=0.35, ow=mw(0.005, 0.002))
    wall = rect(L0, 0.15, L1, 0.66)
    cv.shape(wall, stone, bevel=0, shadow=0, outline=0, grad=0)
    cv.shape(rect(L0, 0.15, L1, 0.215), lighten(stone, 0.08), bevel=0.01, shadow=0.25)
    cv.mul(rect(L0, 0.198, L1, 0.206), 0.3)
    # windows between the columns
    sp = 0.13
    ks = range(-7, 8)
    for k in ks:
        xm = 0.5 + (k + 0.5) * sp
        if xm < XMIN - 0.1 or xm > XMAX + 0.1:
            continue
        for (y0, y1) in ((0.245, 0.315), (0.37, 0.58)):
            wm = rect(xm - 0.034, y0, xm + 0.034, y1)
            cv.shape(wm, vgrad('#ffe0a0', '#e09a40', y0, y1), bevel=0.004, depth=-1, shadow=0, gloss=0, outline=0.5,
                     ow=mw(0.006, 0.0025))
            cv.mul(union(rect(xm - 0.003, y0, xm + 0.003, y1), rect(xm - 0.034, (y0 + y1) / 2 - 0.003, xm + 0.034, (y0 + y1) / 2 + 0.003)) * wm,
                   0.6)
        cv.shape(rect(xm - 0.042, 0.355, xm + 0.042, 0.37), lighten(stone, 0.05), bevel=0.004, shadow=0.2)
    # giant Corinthian half-columns
    cw = 0.024
    for k in ks:
        x = 0.5 + k * sp
        if x < XMIN - 0.05 or x > XMAX + 0.05:
            continue
        col = rect(x - cw, 0.24, x + cw, 0.635)
        cv.shape(col, cylf(lighten(stone, 0.1), x, 0, cw, 90, spec=0.25, amb=0.5), bevel=0.006, shadow=0.35, grad=0,
                 sh_off=(0.012, 0.006))
        fl = rects([(x + u * cw - mw(0.003, 0.0012), 0.25, x + u * cw + mw(0.003, 0.0012), 0.63) for u in (-0.5, 0.0, 0.5)])
        cv.mul(fl * col, 0.18)
        cap = union(rect(x - cw * 1.5, 0.215, x + cw * 1.5, 0.232), poly([(x - cw * 1.35, 0.232), (x + cw * 1.35, 0.232),
                                                                           (x + cw, 0.255), (x - cw, 0.255)]),
                    ell(x - cw * 1.2, 0.236, cw * 0.38), ell(x + cw * 1.2, 0.236, cw * 0.38))
        cv.shape(cap, lighten(stone, 0.12), bevel=0.005, shadow=0.2, outline=0.4, ow=mw(0.005, 0.002))
        cv.shape(rect(x - cw * 1.3, 0.625, x + cw * 1.3, 0.66), lighten(stone, 0.05), bevel=0.005, shadow=0.2)
    # rusticated ground floor with lit doors
    gf = rect(L0, 0.66, L1, 0.84)
    cv.shape(gf, darken(stone, 0.08), bevel=0.006, shadow=0.2)
    cv.mul(rects([(L0, y, L1, y + mw(0.008, 0.003)) for y in np.arange(0.69, 0.84, 0.035)]) * gf, 0.3)
    for k in ks:
        xm = 0.5 + (k + 0.5) * sp
        if xm < XMIN - 0.1 or xm > XMAX + 0.1:
            continue
        big = abs(xm - 0.5) < 0.1
        w = 0.05 if big else 0.032
        y0 = 0.70 if big else 0.715
        dm = union(rect(xm - w, y0, xm + w, 0.84), ell(xm, y0, w))
        cv.shape(dm, vgrad('#ffd890', '#d08a3a', y0 - w, 0.84), bevel=0.004, depth=-1, shadow=0, gloss=0, outline=0.5)
        if big:
            cv.glow(dm, '#ffc060', 0.05, 0.6)
    # street
    cv.over(vgrad('#2a2a34', '#121218', 0.84, 1.0), band(0.84, 1.01))
    # evening light: cooler at the top, lamplight warm low down
    cv.img =cv.img * (vgrad('#a4aed8', '#ffffff', 0.08, 0.62) * band(0.07, 0.84)[..., None] + (1 - band(0.07, 0.84)[..., None]))
    lamps = [0.16, 0.84] + ([-0.16, 1.16] if WIDE else [])
    for x in lamps:
        d = np.sqrt((XN - x) ** 2 + ((YN - 0.58) * 1.2) ** 2)
        cv.add('#ffb860', np.clip(1 - d / 0.32, 0, 1) ** 2 * 0.55)
        cv.add('#ffb860', np.clip(1 - np.abs(XN - x) / 0.03, 0, 1) * band(0.86, 1.0) * np.clip((YN - 0.84) / 0.16, 0, 1) * 0.35)
    for x in lamps:
        cv.shape(union(rect(x - 0.008, 0.60, x + 0.008, 0.95), rect(x - 0.02, 0.93, x + 0.02, 0.96)), '#1c2420', bevel=0.004,
                 shadow=0.3, outline=0.5)
        lan = poly([(x - 0.028, 0.545), (x + 0.028, 0.545), (x + 0.02, 0.605), (x - 0.02, 0.605)])
        cv.glow(lan, '#ffcf70', 0.04, 0.9)
        cv.shape(lan, '#ffe8a8', bevel=0.004, gloss=0.6, shadow=0, outline=0.6)
        cv.shape(poly([(x - 0.034, 0.548), (x, 0.52), (x + 0.034, 0.548)]), '#1c2420', bevel=0.003, shadow=0, outline=0.5)
    # the crowd arriving for a Friday Evening Discourse
    people = [(0.30, 0.975, 0.24, 'g', 1, '#25222b'), (0.40, 0.985, 0.22, 'l', 1, '#4a2a3a'),
              (0.62, 0.98, 0.23, 'g', -1, '#2a2a36'), (0.70, 0.99, 0.21, 'l', -1, '#2c3a4a'),
              (0.52, 0.93, 0.18, 'g', -1, '#30282a')]
    if WIDE:
        people += [(0.205, 0.97, 0.24, 'g', 1, '#26262e'),(0.92, 0.985, 0.22, 'g', -1, '#2a2430'),
                   (1.01, 0.97, 0.21, 'l', -1, '#4a3a2a'), (1.12, 0.985, 0.23, 'g', -1, '#2a2a36'),
                   (0.255, 0.93, 0.17, 'l', 1, '#3a2a40'),(0.82, 0.93, 0.17, 'l', -1, '#3a2a3a')]
    people.sort(key=lambda p: p[1])
    for (x, b, s, kind, d, col) in people:
        rd = 1 if x < 0.5 else -1
        if kind == 'g':
            gent(cv, x, b, s, d, col, rimdir=-rd)
        else:
            lady(cv, x, b, s, d, col, shawl=lighten(col, 0.25), rimdir=-rd)
    if WIDE:
        # a carriage waiting in Albemarle Street (left)
        cx0 = -0.13
        cv.shape(rrect(cx0 - 0.11, 0.77, cx0 + 0.05, 0.89, 0.02), '#1e1a1c', bevel=0.01, gloss=0.3, shadow=0.3)
        cv.over('#ffcf80', rect(cx0 - 0.08, 0.79, cx0 - 0.02, 0.84) * 0.7)
        cv.shape(rect(cx0 + 0.02, 0.73, cx0 + 0.07, 0.75), '#1e1a1c', bevel=0.004, shadow=0.2)
        for wx, wr in ((cx0 - 0.08, 0.05), (cx0 + 0.03, 0.04)):
            cv.shape(ring(wx, 0.93, wr, wr, 0.008), '#2a2420', bevel=0.003, shadow=0.2, outline=0.4)
        hx = cx0 + 0.16
        horse = union(ell(hx, 0.835, 0.07, 0.033),
                      poly([(hx + 0.04, 0.82), (hx + 0.075, 0.75), (hx + 0.095, 0.76), (hx + 0.07, 0.835)]),
                      rot(ell(hx + 0.10, 0.765, 0.035, 0.014), -35, hx + 0.10, 0.765),
                      lines([((hx - 0.05, 0.85), (hx - 0.055, 0.955)), ((hx - 0.03, 0.85), (hx - 0.02, 0.955)),
                             ((hx + 0.035, 0.85), (hx + 0.03, 0.955)), ((hx + 0.055, 0.85), (hx + 0.065, 0.955))], 0.012),
                      line([(hx - 0.068, 0.825), (hx - 0.09, 0.89)], 0.014))
        cv.shape(horse, '#3a2618', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5)
        cv.add('#ffc878', np.clip(horse - shift(horse, -0.004, 0.003), 0, 1) * 0.5)
        cv.shape(line([(cx0 + 0.05, 0.84), (hx - 0.06, 0.835)], 0.006), '#1a1412', bevel=0, shadow=0, outline=0.3)
    return fin(cv, 'gold', 'gold')


# ============================================================== 12. Dynamo Works (building)
def hz_dynamo_works():
    cv = Canvas(71312)
    cv.fill(vgrad('#6a3a2a', '#3a2218', 0.1, 0.7))
    back = band(0.1, 0.70)
    brickwork(cv, back, -0.3, 1.3, 0.12, 0.70, k=0.18)
    # tall windows in the back wall
    for x in (0.20, 0.50, 0.80):
        wm = union(rect(x - 0.07, 0.30, x + 0.07, 0.62), ell(x, 0.30, 0.07))
        cv.shape(wm, vgrad('#dfe8ee', '#a8bccb', 0.23, 0.62), bevel=0.006, depth=-1, shadow=0, gloss=0, outline=0.5)
        cv.mul(rects([(x - 0.003, 0.23, x + 0.003, 0.62), (x - 0.07, 0.42, x + 0.07, 0.426), (x - 0.07, 0.52, x + 0.07, 0.526)]) * wm, 0.5)
    # roof with skylights
    cv.over(vgrad('#2a2420', '#3a302a', 0.0, 0.12), band(-0.1, 0.12))
    for x in np.arange(-0.3, 1.3, 0.22):
        cv.over(vgrad('#f4f2e8', '#c8ccd0', 0.02, 0.10), rect(x, 0.02, x + 0.15, 0.10) * 0.95)
    cv.mul(lines([((x, 0.0), (x + 0.11, 0.12)) for x in np.arange(-0.3, 1.3, 0.11)], mw(0.012, 0.004)), 0.6)
    # floor
    cv.over(vgrad('#5a524a', '#2e2a26', 0.70, 1.0), band(0.70, 1.01))
    # shafts of daylight from the skylights
    sh = polys([[(x, 0.10), (x + 0.15, 0.10), (x + 0.42, 0.95), (x + 0.27, 0.95)] for x in np.arange(-0.3, 1.3, 0.22)], soft=8)
    cv.add('#fff2d0', sh * vgrad('#ffffff', '#606060', 0.1, 0.95)[..., 0] * 0.16)
    # travelling crane girder with a hook carrying an armature
    iron = '#26282c'
    cv.shape(rect(XMIN - 0.05, 0.155, XMAX + 0.05, 0.205), iron, bevel=0.008, shadow=0.35)
    cv.add('#6a6e74', lines([((x, 0.16), (x + 0.04, 0.20)) for x in np.arange(XMIN, XMAX, 0.04)], mw(0.006, 0.002))
           * rect(XMIN, 0.16, XMAX, 0.20) * 0.5)
    tx = 0.66
    cv.shape(rect(tx - 0.05, 0.19, tx + 0.05, 0.24), '#d4a640', bevel=0.008, shadow=0.25)
    cv.shape(line([(tx, 0.24), (tx, 0.33)], mw(0.01, 0.004)), '#1a1a1c', bevel=0, shadow=0, outline=0.3)
    cv.shape(lines([((tx, 0.33), (tx - 0.09, 0.39)), ((tx, 0.33), (tx + 0.09, 0.39))], mw(0.009, 0.0035)), '#1a1a1c', bevel=0,
             shadow=0, outline=0.3)
    arm = rrect(tx - 0.12, 0.385, tx + 0.12, 0.465, 0.012)
    cv.shape(rect(tx - 0.17, 0.418, tx + 0.17, 0.432), '#9aa0a8', bevel=0.004, shadow=0.25)
    cv.shape(arm, cylf('#d27a3c', 0, 0.425, 0.04, 0, spec=0.45), bevel=0.008, gloss=0.5, shadow=0.35, grad=0)
    cv.mul(rects([(x, 0.385, x + mw(0.007, 0.0025), 0.465) for x in np.arange(tx - 0.11, tx + 0.12, 0.022)]) * arm, 0.4)
    # dynamo field frames on the floor
    def frame(cx, cy, R, armature=True):
        cv.shape(rect(cx - R * 1.05, cy + R * 0.7, cx + R * 1.05, cy + R * 1.12), '#3a3c40', bevel=0.01, shadow=0.35)
        rm = sub(ell(cx, cy, R), ell(cx, cy, R * 0.70))
        poles = Z()
        for k in range(6):
            a = 360.0 * k / 6 + 30
            poles = union(poles, rot(rect(cx - R * 0.14, cy - R * 0.74, cx + R * 0.14, cy - R * 0.5), a, cx, cy))
        cv.shape(union(rm, poles), iron, bevel=R * 0.12, gloss=0.35, shadow=0.4)
        coils = Z()
        for k in range(6):
            a = 360.0 * k / 6 + 30
            coils = union(coils, rot(rect(cx - R * 0.2, cy - R * 0.66, cx + R * 0.2, cy - R * 0.56), a, cx, cy))
        cv.shape(coils, '#c8703a', bevel=0.004, gloss=0.4, shadow=0, outline=0.4, ow=mw(0.005, 0.002))
        if armature:
            cv.shape(ell(cx, cy, R * 0.45), cylf('#d88040', cx, cy, R * 0.45, 90, spec=0.35), bevel=R * 0.1, gloss=0.5,
                     shadow=0.3, grad=0)
            cv.mul(lines([((cx + R * 0.45 * math.cos(a), cy + R * 0.45 * math.sin(a)), (cx + R * 0.2 * math.cos(a), cy + R * 0.2 * math.sin(a)))
                          for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], mw(0.006, 0.002)) * ell(cx, cy, R * 0.45), 0.4)
            cv.shape(ell(cx, cy, R * 0.12), '#9aa0a8', bevel=R * 0.05, gloss=0.6, shadow=0)
    frame(0.33, 0.64, 0.19)
    frame(0.76, 0.72, 0.12, armature=False)
    if WIDE:
        frame(-0.05, 0.70, 0.14)
        frame(1.10, 0.66, 0.16)
    return fin(cv, 'steel')


# ============================================================== 13. Electrical Laboratory (building)
def hz_electrical_laboratory():
    cv = Canvas(71313)
    cv.fill(vgrad('#6a7660', '#4a5444', 0.0, 0.66))
    # tall windows at both sides
    for (x0, x1) in ((0.065, 0.165), (0.835, 0.935)):
        wm = union(rect(x0, 0.16, x1, 0.64), ell((x0 + x1) / 2, 0.16, (x1 - x0) / 2))
        cv.shape(wm, vgrad('#f4f6ee', '#c8d8e0', 0.1, 0.64), bevel=0.006, depth=-1, shadow=0, gloss=0, outline=0.5)
        xm = (x0 + x1) / 2
        cv.mul(rects([(xm - 0.003, 0.1, xm + 0.003, 0.64), (x0, 0.33, x1, 0.336), (x0, 0.49, x1, 0.496)]) * wm, 0.5)
        cv.add('#fff6d8', poly([(x0, 0.64), (x1, 0.64), (x1 + (0.25 if x0 < 0.5 else -0.05), 0.70), (x0 + (0.1 if x0 < 0.5 else -0.2), 0.70)]) * 0.2)
    # wainscot
    cv.over(vgrad('#5a3a22', '#3a2414', 0.5, 0.66), band(0.50, 0.66) * (XN > 0.17) * (XN < 0.83))
    # blackboard with chalk field-line diagram
    cv.shape(rect(0.22, 0.12, 0.78, 0.47), '#6a4428', bevel=0.012, shadow=0.35)
    bb = rect(0.245, 0.14, 0.755, 0.45)
    cv.shape(bb, '#1f2e28', bevel=0.006, depth=-1, shadow=0, gloss=0, outline=0.5)
    cv.add('#3a4a44', np.clip((noise(cv.rng, 12, 2) - 0.4), 0, 1) * bb * 0.5)
    cw = mw(0.009, 0.0035)
    chalk = np.clip(rect(0.455, 0.282, 0.545, 0.308) - rect(0.462, 0.288, 0.538, 0.302), 0, 1)
    for (rx, ry) in ((0.10, 0.06), (0.15, 0.10), (0.20, 0.13)):
        chalk = union(chalk, arc(0.5, 0.295, rx, ry, 190, 350, cw), arc(0.5, 0.295, rx, ry, 10, 170, cw))
    chalk = union(chalk, lines([((0.30, 0.295), (0.44, 0.295)), ((0.56, 0.295), (0.70, 0.295))], cw))
    cv.over('#eef2ea', np.clip(chalk, 0, 1) * bb * 0.85)
    cv.shape(rect(0.22, 0.46, 0.78, 0.48), '#6a4428', bevel=0.004, shadow=0.2)
    # the bench
    top = rect(0.04, 0.655, 0.96, 0.70)
    cv.shape(top, hgrad('#a06a3a', '#7a4a26', 0.04, 0.96), bevel=0.01, gloss=0.6, shadow=0.35)
    fr = rect(0.07, 0.70, 0.93, 0.93)
    cv.shape(fr, '#4a2c18', bevel=0.012, gloss=0.2)
    for x0 in (0.10, 0.39, 0.66):
        cv.shape(rect(x0, 0.73, x0 + 0.24, 0.80), '#5a3820', bevel=0.006, shadow=0, outline=0.4)
        cv.shape(ell(x0 + 0.12, 0.765, 0.012), '#d6a640', bevel=0.004, gloss=0.6, shadow=0)
    # brass galvanometer
    gx, gy = 0.30, 0.565
    cv.shape(rect(gx - 0.08, 0.625, gx + 0.08, 0.66), '#5a3820', bevel=0.006, shadow=0.3)
    cv.shape(ell(gx, gy, 0.085), '#d6a640', bevel=0.02, gloss=0.6, shadow=0.35)
    cv.shape(ell(gx, gy, 0.064), '#f2ead2', bevel=0.008, depth=-1, shadow=0, gloss=0.2, outline=0.4)
    ticks = lines([((gx + 0.055 * math.cos(math.radians(a)), gy + 0.055 * math.sin(math.radians(a))),
                    (gx + 0.044 * math.cos(math.radians(a)), gy + 0.044 * math.sin(math.radians(a)))) for a in range(200, 341, 20)],
                  mw(0.006, 0.0022))
    cv.mul(ticks, 0.7)
    cv.shape(line([(gx, gy + 0.015), (gx + 0.03, gy - 0.045)], mw(0.008, 0.003)), '#b02a20', bevel=0, shadow=0, outline=0.3)
    cv.shape(ell(gx, gy + 0.015, 0.009), '#3a3030', bevel=0, shadow=0, outline=0.2)
    # glass battery jars
    for x in (0.50, 0.60):
        m = rect(x - 0.035, 0.53, x + 0.035, 0.66)
        cv.over('#1a2a28', m * 0.5)
        cv.over('#8ad0c0', rect(x - 0.03, 0.57, x + 0.03, 0.655) * 0.55)
        cv.shape(rect(x - 0.008, 0.50, x + 0.008, 0.62), '#5a5e66', bevel=0.003, shadow=0, outline=0.3, ow=mw(0.005, 0.002))
        cv.over('#e0f2f6', np.clip(m - rect(x - 0.028, 0.535, x + 0.028, 0.66), 0, 1) * 0.6)
        cv.add('#ffffff', rect(x - 0.026, 0.545, x - 0.018, 0.65) * 0.5)
    cv.shape(line(bez((0.508, 0.505), (0.55, 0.47), (0.592, 0.505)), mw(0.008, 0.003)), '#d07a3a', bevel=0, shadow=0, outline=0.3)
    cv.shape(line(bez((0.39, 0.60), (0.43, 0.70), (0.492, 0.505)), mw(0.008, 0.003)), '#d07a3a', bevel=0, shadow=0, outline=0.3)
    # a loose coil of copper wire
    cv.shape(rect(0.70, 0.635, 0.88, 0.66), '#5a3820', bevel=0.006, shadow=0.3)
    for i in range(4):
        cm = ring(0.79, 0.625 - i * 0.026, 0.072, 0.026, mw(0.014, 0.006))
        cv.shape(cm, '#f09a48', bevel=0.004, gloss=0.7, shadow=0.25, outline=0.6, ow=mw(0.007, 0.0025))
    return fin(cv, 'steel')


# ============================================================== 14. Substation (building)
def hz_substation():
    cv = Canvas(71314)
    K.sky(cv, 'day', ground='#9a968a', horizon=0.70, clouds=0.3)
    steel = '#9aa4ae'
    # gantries and busbars
    lw = mw(0.011, 0.004)
    for x in (0.13, 0.87):
        cv.shape(lattice(x, 0.72, 0.52, wb=0.14, wt=0.08, n=5, lw=lw), steel, bevel=0, shadow=0.2, outline=0.45, ow=mw(0.006, 0.0025))
    beam = union(rect(0.10, 0.20, 0.90, 0.21), rect(0.10, 0.245, 0.90, 0.255),
                 lines([((x, 0.205), (x + 0.04, 0.25)) for x in np.arange(0.10, 0.88, 0.04)], lw * 0.6))
    cv.shape(beam, steel, bevel=0, shadow=0.2, outline=0.45, ow=mw(0.006, 0.0025))
    for x in (0.30, 0.50, 0.70):
        ins = ells([(x, 0.265 + i * 0.013, 0.014, 0.006) for i in range(4)])
        cv.shape(ins, '#f4f2ee', bevel=0, shadow=0, outline=0.45, ow=mw(0.005, 0.002))
    cv.shape(rect(0.14, 0.315, 0.86, 0.325), '#c8ccd2', bevel=0, shadow=0.2, outline=0.45, ow=mw(0.006, 0.002))
    # the brick switch house behind
    cv.shape(rect(0.38, 0.44, 0.62, 0.62), '#a5583c', bevel=0.01, shadow=0.2)
    cv.shape(poly([(0.36, 0.445), (0.50, 0.39), (0.64, 0.445)]), '#4a4f58', bevel=0.008, shadow=0.15)
    # two transformers with cooling fins and porcelain bushings
    for (x0, x1) in ((0.16, 0.46), (0.54, 0.84)):
        xm = (x0 + x1) / 2
        for bx in (x0 + 0.06, xm, x1 - 0.06):
            cv.shape(line([(bx, 0.39), (bx + (0.5 - bx) * 0.15, 0.325)], mw(0.006, 0.0022)), '#3a3e44', bevel=0, shadow=0, outline=0.2)
        tb = rect(x0, 0.53, x1, 0.80)
        cv.shape(tb, '#7f8892', bevel=0.016, gloss=0.3, shadow=0.4)
        cv.shape(rect(x0 - 0.01, 0.515, x1 + 0.01, 0.54), '#6a727c', bevel=0.006, shadow=0.15)
        fins = rects([(x, 0.585, x + mw(0.012, 0.006), 0.79) for x in np.arange(x0 + 0.02, x1 - 0.015, mw(0.03, 0.016))])
        cv.mul(fins * tb, 0.35)
        cv.add('#ffffff', rects([(x + mw(0.012, 0.006), 0.585, x + mw(0.018, 0.009), 0.79) for x in np.arange(x0 + 0.02, x1 - 0.015, mw(0.03, 0.016))]) * tb * 0.12)
        for bx in (x0 + 0.06, xm, x1 - 0.06):
            bm = Z()
            for i in range(5):
                y = 0.51 - i * 0.024
                bm = union(bm, ell(bx, y, 0.019, 0.008))
            bm = union(bm, rect(bx - 0.011, 0.39, bx + 0.011, 0.52))
            cv.shape(bm, '#f6f4f0', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5, ow=mw(0.006, 0.0025))
            cv.shape(ell(bx, 0.39, 0.012), '#8a8f96', bevel=0.004, shadow=0)
        sg = poly([(xm, 0.545), (xm + 0.035, 0.60), (xm - 0.035, 0.60)])
        cv.shape(sg, '#f0c020', bevel=0.004, gloss=0.3, shadow=0, outline=0.6)
        cv.over('#1a1a1a', poly([(xm + 0.004, 0.556), (xm - 0.008, 0.578), (xm + 0.002, 0.576), (xm - 0.004, 0.594), (xm + 0.01, 0.57), (xm + 0.0, 0.572)]) * 0.9)
    # fence in front
    fx = list(np.arange(XMIN + 0.02, XMAX, 0.12))
    fence = union(rects([(x - 0.008, 0.80, x + 0.008, 0.94) for x in fx]), rect(XMIN, 0.80, XMAX, 0.808))
    mesh = lines([((x, 0.81), (x + 0.12, 0.93)) for x in np.arange(XMIN - 0.12, XMAX, 0.03)] +
                 [((x + 0.12, 0.81), (x, 0.93)) for x in np.arange(XMIN - 0.12, XMAX, 0.03)], mw(0.004, 0.0015))
    cv.over('#3a3e44', mesh * band(0.81, 0.93) * 0.35)
    cv.shape(fence, '#5a6068', bevel=0.004, shadow=0.25, outline=0.45)
    return fin(cv, 'steel')


# ============================================================== 15. Adams Power Plant (World Wonder)
def hz_adams_power_plant():
    cv = Canvas(71315)
    stone = '#d6cdb8'
    cv.fill(vgrad(lighten(stone, 0.05), darken(stone, 0.12), 0.0, 0.62))
    n = noise(cv.rng, 14, 3)
    cv.img = np.clip(cv.img * (0.95 + 0.1 * n[..., None]), 0, 1)
    stonework(cv, band(0.0, 0.62), XMIN - 0.1, XMAX + 0.1, 0.02, 0.62, mw(0.06, 0.035), mw(0.12, 0.08), k=0.1)
    # tall round-arched windows, the mist of the falls beyond
    sp = 0.30
    for k in range(-3, 4):
        x = 0.42 + k * sp
        if x < XMIN - 0.1 or x > XMAX + 0.1:
            continue
        if ICON and (x < 0.3 or x > 0.9):
            continue
        w = 0.085
        wm = union(rect(x - w, 0.22, x + w, 0.585), ell(x, 0.22, w))
        cv.shape(union(rect(x - w - 0.02, 0.21, x + w + 0.02, 0.60), ell(x, 0.21, w + 0.02)), lighten(stone, 0.1), bevel=0.012, shadow=0.2)
        cv.shape(wm, vgrad('#eef4f8', '#c4d4dc', 0.13, 0.58), bevel=0.006, depth=-1, shadow=0, gloss=0, outline=0.5)
        mist = np.clip((noise(cv.rng, 8, 4) - 0.35) * 1.8, 0, 1)
        cv.over('#4a6a5a', wm * band(0.48, 0.60) * 0.35)
        cv.over('#ffffff', wm * mist * 0.6)
        cv.mul(rects([(x - 0.004, 0.13, x + 0.004, 0.585), (x - w, 0.34, x + w, 0.347), (x - w, 0.46, x + w, 0.467)]) * wm, 0.45)
        cv.shape(poly([(x - 0.018, 0.115), (x + 0.018, 0.115), (x + 0.012, 0.15), (x - 0.012, 0.15)]), lighten(stone, 0.15),
                 bevel=0.004, shadow=0.15)
    cv.shape(rect(XMIN - 0.05, 0.035, XMAX + 0.05, 0.07), lighten(stone, 0.08), bevel=0.008, shadow=0.25)
    cv.shape(rect(XMIN - 0.05, 0.60, XMAX + 0.05, 0.635), darken(stone, 0.1), bevel=0.006, shadow=0.2)
    # polished floor
    cv.over(vgrad('#8a6250', '#3e2a22', 0.635, 1.0), band(0.635, 1.01))
    cv.mul(lines([((0.5 + (x - 0.5) * 0.25, 0.635), (x, 1.0)) for x in np.arange(-1.5, 2.5, 0.2)], mw(0.006, 0.0025)) * band(0.635, 1.0), 0.25)
    # the row of generators, receding
    gens = [(0.30, 0.92, 0.20), (0.665, 0.775, 0.135), (0.895, 0.70, 0.095)]
    if WIDE:
        gens = [(-0.12, 0.99, 0.23)] + gens + [(1.07, 0.665, 0.07), (1.21, 0.645, 0.055)]
    for (x, b, rx) in sorted(gens, key=lambda g: g[1]):
        refl = ell(x, b + rx * 0.35, rx * 0.9, rx * 0.22)
        cv.add('#2a6a50', blur(refl, 0.02) * 0.2)
        drum_gen(cv, x, b, rx, rx * 0.95)
    return fin(cv, 'gold', 'gold')


# ============================================================== 16. Institution of Electrical Engineers (National Wonder)
def hz_institution_of_electrical_engineers():
    cv = Canvas(71316)
    cv.fill(vgrad('#7a94b6', '#dfe2e0', 0.0, 0.68))
    n = noise(cv.rng, 4, 3)
    cv.over('#f4f4f2', np.clip((n - 0.5) * 2.0, 0, 1) * 0.5 * band(-1, 0.66))
    pstone = '#e6e1d4'
    # the Thames on the left, embankment wall
    riv = poly([(XMIN - 0.1, 0.62), (0.34, 0.62), (0.22, 1.02), (XMIN - 0.1, 1.02)])
    cv.over(vgrad('#8a9c8c', '#3f5448', 0.62, 1.0), riv)
    cv.add('#ffffff', riv * np.clip((np.sin(YN * 140 + noise(cv.rng, 20, 2) * 6) - 0.75) * 3, 0, 1) * 0.25)
    if WIDE:
        # Waterloo Bridge far off and a sailing barge
        cv.shape(rect(XMIN - 0.05, 0.585, 0.05, 0.615), '#b8b4aa', bevel=0.004, shadow=0.1)
        cv.mul(ells([(x, 0.62, 0.025, 0.012) for x in np.arange(XMIN, 0.05, 0.07)]), 0.5)
        bx = -0.08
        cv.shape(poly([(bx - 0.08, 0.80), (bx + 0.09, 0.80), (bx + 0.07, 0.83), (bx - 0.07, 0.83)]), '#3a2a20', bevel=0.006, shadow=0.2)
        cv.shape(poly([(bx, 0.795), (bx, 0.58), (bx + 0.07, 0.78)]), '#9a4a2a', bevel=0.008, shadow=0.15)
        cv.shape(poly([(bx - 0.005, 0.795), (bx - 0.005, 0.62), (bx - 0.06, 0.785)]), '#8a3f24', bevel=0.008, shadow=0.15)
    # the embankment: pavement and parapet
    pav = poly([(0.34, 0.62), (XMAX + 0.1, 0.62), (XMAX + 0.1, 1.02), (0.22, 1.02)])
    cv.over(vgrad('#b8b4aa', '#8a867c', 0.62, 1.0), pav)
    cv.shape(line([(0.345, 0.615), (0.225, 1.02)], mw(0.022, 0.01)), '#cfcbc0', bevel=0.006, shadow=0.25)
    # Savoy Place
    x0, x1 = 0.30, (XMAX + 0.05 if WIDE else 1.0)
    cv.shape(rect(x0, 0.215, x1, 0.25), '#5a6470', bevel=0.008, shadow=0.2)
    for x in np.arange(x0 + 0.05, x1, 0.12):
        cv.shape(poly([(x - 0.02, 0.25), (x - 0.02, 0.205), (x, 0.19), (x + 0.02, 0.205), (x + 0.02, 0.25)]), '#6a7480', bevel=0.004, shadow=0.1)
    bld = rect(x0, 0.25, x1, 0.79)
    cv.shape(bld, pstone, bevel=0.01, shadow=0.3, grad=0.1)
    stonework(cv, bld, x0, x1, 0.27, 0.79, mw(0.06, 0.03), mw(0.2, 0.1), k=0.08)
    cv.shape(rect(0.57, 0.20, 0.71, 0.79), lighten(pstone, 0.05), bevel=0.01, shadow=0.25)
    cv.shape(poly([(0.555, 0.205), (0.64, 0.155), (0.725, 0.205)]), lighten(pstone, 0.05), bevel=0.008, shadow=0.2)
    for y in (0.33, 0.47):
        cv.shape(rect(x0, y - 0.012, x1, y), lighten(pstone, 0.06), bevel=0.003, shadow=0.15)
    wm = Z()
    for x in np.arange(x0 + 0.045, x1 - 0.02, 0.075):
        if 0.55 < x < 0.73:
            continue
        for y in (0.27, 0.36, 0.49, 0.60):
            wm = union(wm, rect(x - 0.019, y, x + 0.019, y + 0.065))
    for y in (0.27, 0.36):
        wm = union(wm, rect(0.62, y, 0.66, y + 0.065))
    cv.shape(wm, vgrad('#3a4658', '#5a6a80', 0.27, 0.68), bevel=0.003, depth=-1, shadow=0, gloss=0, outline=0.4, ow=mw(0.006, 0.0025))
    # tall arched entrance
    ent = union(rect(0.595, 0.55, 0.685, 0.79), ell(0.64, 0.55, 0.045))
    cv.shape(union(rect(0.585, 0.54, 0.695, 0.79), ell(0.64, 0.54, 0.055)), lighten(pstone, 0.1), bevel=0.008, shadow=0.2)
    cv.shape(ent, vgrad('#4a3a2a', '#d8a860', 0.5, 0.79), bevel=0.004, depth=-1, shadow=0, gloss=0, outline=0.5)
    cv.shape(rect(x0 - 0.01, 0.785, x1, 0.81), '#c8c2b4', bevel=0.004, shadow=0.15)
    # Faraday's statue on its pedestal in front
    sx = 0.42
    cv.shape(rect(sx - 0.085, 0.86, sx + 0.085, 0.93), '#9a968c', bevel=0.01, shadow=0.35)
    cv.shape(rect(sx - 0.055, 0.66, sx + 0.055, 0.865), '#b0aca2', bevel=0.012, shadow=0.3)
    cv.shape(rect(sx - 0.07, 0.645, sx + 0.07, 0.675), '#c4c0b6', bevel=0.006, shadow=0.15)
    fm = X.figure(sx, 0.65, 0.33, arm='out')
    fm = union(fm, ring(sx + 0.14, 0.40, 0.022, 0.022, mw(0.012, 0.005)))
    cv.shape(fm, '#6a5a3a', bevel=0.018, gloss=0.55, shadow=0.35, outline=0.6)
    cv.add('#8aa080', np.clip(fm - shift(fm, 0.008, 0.006), 0, 1) * 0.35)
    return fin(cv, 'silver', 'silver')


# ============================================================== 17. Battery Cell Plant (building)
def hz_battery_cell_plant():
    cv = Canvas(71317)
    cv.fill(vgrad('#eef1f4', '#cfd6dc', 0.0, 0.66))
    cv.mul(rects([(x, 0.12, x + mw(0.006, 0.0025), 0.66) for x in np.arange(XMIN, XMAX, 0.16)]), 0.08)
    # ceiling light strips
    for y, w in ((0.035, 0.022), (0.085, 0.016)):
        for x in np.arange(XMIN + 0.02, XMAX, 0.24):
            m = rect(x, y, x + 0.16, y + w)
            cv.glow(m, '#ffffff', 0.02, 0.5)
            cv.over('#ffffff', m)
    # floor
    cv.over(vgrad('#c4ccd2', '#9aa4ac', 0.66, 1.0), band(0.66, 1.01))
    cv.mul(lines([((0.5 + (x - 0.5) * 0.3, 0.66), (x, 1.0)) for x in np.arange(-1.5, 2.5, 0.2)], mw(0.006, 0.0025)) * band(0.66, 1.0), 0.1)
    # the coating line: cabinet, rollers, foil ribbons
    L0, L1 = (0.06, 0.94) if not WIDE else (XMIN - 0.05, XMAX + 0.05)
    cab = rect(L0, 0.47, L1, 0.66)
    cv.shape(cab, vgrad('#e2e6ea', '#aeb6be', 0.47, 0.66), bevel=0.012, gloss=0.3, shadow=0.35, grad=0)
    cv.over('#3a7ac8', rect(L0, 0.50, L1, 0.515) * 0.85)
    xs = list(np.arange(0.12, 0.90, 0.095)) if not WIDE else list(np.arange(XMIN + 0.02, XMAX, 0.095))
    up, dn = 0.27, 0.40
    for i, x in enumerate(xs):
        y = up if i % 2 == 0 else dn
        cv.shape(rect(x - 0.008, y, x + 0.008, 0.48), '#8a929a', bevel=0.003, shadow=0.15, outline=0.35, ow=mw(0.005, 0.002))
    cop = [(x, (up if i % 2 == 0 else dn) - 0.03 * (1 if i % 2 == 0 else -1)) for i, x in enumerate(xs)]
    sil = [(x, (up if i % 2 == 0 else dn) + 0.045 * (1 if i % 2 == 0 else -1) + 0.0) for i, x in enumerate(xs)]
    fw = mw(0.026, 0.012)
    cv.shape(line(sil, fw), cylf('#dfe6ee', 0, 0.4, 0.2, 0, spec=0.5), bevel=0.006, gloss=0.8, shadow=0.25, outline=0.45, grad=0)
    cv.shape(line(cop, fw), '#e08a4a', bevel=0.006, gloss=0.8, shadow=0.25, outline=0.45)
    for i, x in enumerate(xs):
        y = up if i % 2 == 0 else dn
        cv.shape(ell(x, y, 0.03), '#4a5058', bevel=0.012, gloss=0.6, shadow=0.15, outline=0.5)
        cv.shape(ell(x, y, 0.01), '#c8ccd2', bevel=0.004, shadow=0)
    # tray of green cells in front
    tx0, tx1 = 0.31, 0.69
    cv.shape(poly([(tx0, 0.76), (tx1, 0.76), (tx1 + 0.03, 0.93), (tx0 - 0.03, 0.93)]), '#d8dde2', bevel=0.01, shadow=0.35)
    for r_ in range(3):
        y = 0.80 + r_ * 0.045
        k = r_ / 2.0
        a0, a1 = tx0 + 0.02 - 0.015 * k, tx1 - 0.02 + 0.015 * k
        nn = 7
        for j in range(nn):
            x = a0 + (a1 - a0) * (j + 0.5) / nn
            rr = 0.017 + 0.002 * r_
            cv.shape(union(rect(x - rr, y - 0.035, x + rr, y), ell(x, y, rr, rr * 0.4)), cylf('#2fae4f', x, 0, rr, 90), bevel=0,
                     shadow=0.15, outline=0.5, grad=0, ow=mw(0.005, 0.002))
            cv.shape(ell(x, y - 0.035, rr, rr * 0.4), '#e2e8ee', bevel=0, shadow=0, outline=0.4, ow=mw(0.004, 0.0015))
    # workers in white clean-room suits
    ws = [(0.17, 0.90, 0.36, 1, 70), (0.84, 0.88, 0.32, -1, 40)]
    if WIDE:
        ws += [(-0.12, 0.86, 0.30, 1, 20), (1.12, 0.90, 0.34, -1, 60)]
    for (x, b, s, d, a) in ws:
        m, hand, (hx, hy), hr = human(cv, x, b, s, d, body='#f4f6f8', skin='#eef0f2', hair=None, legs='#e2e6ea', arm=a,
                                      arm2=-10, stride=0.08, sh=0.25)
        cv.shape(ell(hx + d * hr * 0.35, hy + hr * 0.05, hr * 0.6, hr * 0.5), '#3a5a7a', bevel=0, shadow=0, gloss=0.6,
                 outline=0.3, ow=mw(0.004, 0.0015))
        cv.shape(KP.hand_at(hand[0], hand[1], s * 0.035), '#4a7ac0', bevel=0, shadow=0, outline=0.3, ow=mw(0.004, 0.0015))
    return fin(cv, 'steel')


# ============================================================== 18. Battery Recycling Plant (building)
def recycle_arrows(cv, cx, cy, r, col, lw):
    m = Z()
    for k in range(3):
        a0 = -90 + 120 * k + 14
        a1 = a0 + 82
        m = union(m, arc(cx, cy, r, r, a0, a1, lw))
        ae = math.radians(a1 + 2)
        tx, ty = cx + r * math.cos(ae), cy + r * math.sin(ae)
        dx, dy = -math.sin(ae), math.cos(ae)
        nx, ny = math.cos(ae), math.sin(ae)
        h = lw * 1.25
        m = union(m, poly([(tx + nx * h, ty + ny * h), (tx - nx * h, ty - ny * h), (tx + dx * h * 1.5, ty + dy * h * 1.5)]))
    cv.shape(m, col, bevel=lw * 0.3, gloss=0.4, shadow=0.25, outline=0.45)


def hz_battery_recycling_plant():
    cv = Canvas(71318)
    K.sky(cv, 'storm', horizon=0.66, clouds=0.25)
    cv.img = np.clip(cv.img * 1.25 + 0.05, 0, 1)
    # plant building with the recycling sign
    wallm = rect(XMIN - 0.05, 0.18, 0.62, 0.68)
    cv.shape(wallm, '#7d8a96', bevel=0.012, shadow=0.3)
    cv.mul(rects([(x, 0.18, x + mw(0.006, 0.0025), 0.68) for x in np.arange(XMIN, 0.62, mw(0.035, 0.02))]) * wallm, 0.2)
    cv.shape(rect(XMIN - 0.05, 0.16, 0.64, 0.19), '#5a6470', bevel=0.006, shadow=0.2)
    recycle_arrows(cv, 0.24, 0.39, 0.105, '#3fbf4a', mw(0.04, 0.02))
    # steel leaching tanks
    tanks = [(0.86, 0.13, 0.06), (0.72, 0.17, 0.07)] + ([(1.02, 0.16, 0.07), (1.17, 0.13, 0.06)] if WIDE else [])
    for (x, top, r) in tanks:
        tm = union(rect(x - r, top + r * 0.4, x + r, 0.70), ell(x, top + r * 0.4, r, r * 0.55))
        cv.shape(tm, cylf('#b4bec8', x, 0, r, 90, spec=0.45), bevel=0.01, gloss=0.4, shadow=0.35, grad=0)
        cv.mul(rects([(x - r, y, x + r, y + mw(0.006, 0.0025)) for y in np.arange(top + 0.12, 0.7, 0.1)]) * tm, 0.3)
        cv.shape(rect(x + r * 0.55, top + 0.08, x + r * 0.75, 0.70), '#4a5058', bevel=0, shadow=0, outline=0.3)
    cv.shape(lines([((0.60, 0.46), (0.66, 0.46), (0.66, 0.30)), ((0.79, 0.30), (0.79, 0.36))], mw(0.014, 0.006)), '#6a7480',
             bevel=0, shadow=0.2, outline=0.45)
    # concrete yard
    cv.over(vgrad('#a8a49c', '#6e6a64', 0.68, 1.0), band(0.68, 1.01))
    # shredder housing with hopper and hazard stripe
    sx0, sx1 = 0.44, 0.66
    cv.shape(poly([(sx0 - 0.03, 0.44), (sx1 + 0.03, 0.44), (sx1 - 0.01, 0.52), (sx0 + 0.01, 0.52)]), '#6a727c', bevel=0.01, shadow=0.3)
    sh = rect(sx0, 0.51, sx1, 0.80)
    cv.shape(sh, '#58606a', bevel=0.014, gloss=0.3, shadow=0.4)
    hz = rect(sx0, 0.56, sx1, 0.59)
    stripes = lines([((x, 0.60), (x + 0.03, 0.55)) for x in np.arange(sx0 - 0.03, sx1, 0.035)], mw(0.016, 0.009))
    cv.over('#f0c020', hz * 0.95)
    cv.over('#1a1a1a', stripes * hz * 0.9)
    cv.shape(rect(sx0 + 0.04, 0.70, sx1 - 0.04, 0.78), '#141416', bevel=0.004, depth=-1, shadow=0, gloss=0, outline=0.4)
    # the black-mass heap
    heap = ell(0.70, 0.93, 0.21, 0.16) * band(-1, 0.93)
    cv.shape(heap, '#202124', bevel=0.05, gloss=0.25, shadow=0.35)
    cv.add('#5a5e66', heap * np.clip((noise(cv.rng, 40, 2) - 0.6) * 3, 0, 1) * 0.35)
    # inclined conveyor with battery packs
    p0, p1 = (0.06, 0.88), (0.47, 0.50)
    ang = math.degrees(math.atan2(-(p1[1] - p0[1]), p1[0] - p0[0]))
    for t in (0.2, 0.55, 0.85):
        lx, ly = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        cv.shape(rect(lx - 0.007, ly, lx + 0.007, 0.92 if t < 0.5 else 0.80), '#6a7480', bevel=0, shadow=0.2, outline=0.4)
    cv.shape(line([p0, p1], mw(0.035, 0.018)), '#2a2c30', bevel=0.008, gloss=0.3, shadow=0.35)
    cv.shape(line([(p0[0], p0[1] + 0.02), (p1[0], p1[1] + 0.02)], mw(0.012, 0.005)), '#9aa4ae', bevel=0, shadow=0, outline=0.4)
    for t, col in ((0.18, '#3a3e46'), (0.45, '#1e2024'), (0.72, '#4a5058')):
        bx, by = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t - 0.045
        pk = rot(rrect(bx - 0.045, by - 0.028, bx + 0.045, by + 0.028, 0.006), ang, bx, by)
        cv.shape(pk, col, bevel=0.008, gloss=0.4, shadow=0.3, outline=0.55)
        cv.over('#3a9ad0' if t != 0.45 else '#4ac06a', rot(rect(bx - 0.045, by - 0.004, bx + 0.045, by + 0.006), ang, bx, by) * pk * 0.85)
    return fin(cv, 'steel')


# ============================================================== 19. Battery Storage Farm (building)
def container(cv, x0, x1, base, h, depth=0.04, fans=2):
    """White battery container seen three-quarter from the front-left."""
    top = base - h
    d = depth
    front = rect(x0, top, x1, base)
    side = poly([(x1, top), (x1 + d * 0.6, top - d * 0.5), (x1 + d * 0.6, base - d * 0.5), (x1, base)])
    roof = poly([(x0, top), (x1, top), (x1 + d * 0.6, top - d * 0.5), (x0 + d * 0.6, top - d * 0.5)])
    cv.shape(side, '#b8c0c8', bevel=0, shadow=0.3, outline=0.5, grad=0, ow=mw(0.006, 0.0025))
    cv.shape(front, '#f2f4f6', bevel=0.004, shadow=0.3, outline=0.55, gloss=0.2, ow=mw(0.006, 0.0025))
    cv.shape(roof, '#dfe4e8', bevel=0, shadow=0, outline=0.45, grad=0, ow=mw(0.005, 0.002))
    nd = max(2, int((x1 - x0) / 0.06))
    cv.mul(rects([(x0 + (x1 - x0) * i / nd, top + h * 0.12, x0 + (x1 - x0) * i / nd + mw(0.005, 0.002), base - h * 0.06)
                  for i in range(1, nd)]) * front, 0.3)
    for i in range(fans):
        fx = x0 + (x1 - x0) * (i + 0.5) / fans + d * 0.3
        cv.shape(ell(fx, top - d * 0.25, min(0.03, (x1 - x0) * 0.16), d * 0.18), '#3a4048', bevel=0, shadow=0, outline=0.3,
                 ow=mw(0.004, 0.0015))


def hz_battery_storage_farm():
    cv = Canvas(71319)
    K.sky(cv, 'day', horizon=0.52, clouds=0.25)
    K.hills(cv, 0.50, '#7aa068', 0.02)
    K.land(cv, '#6a9a4a', 0.53, haze_col='#bfe0f5', haze=0.4)
    for (x, s, sp) in ((0.14, 0.20, 10), (0.36, 0.16, 50), (0.58, 0.22, 80), (0.80, 0.15, 25)) + \
            (((-0.12, 0.18, 70), (1.04, 0.19, 5), (1.20, 0.14, 40)) if WIDE else ()):
        turbine(cv, x, 0.535, s, spin=sp, lw=mw(0.005, 0.002))
    # gravel pad
    pad = poly([(XMIN - 0.1, 0.62), (XMAX + 0.1, 0.60), (XMAX + 0.1, 1.02), (XMIN - 0.1, 1.02)])
    cv.over(vgrad('#c9c3b4', '#9a9486', 0.6, 1.0), pad)
    cv.add('#ffffff', pad * np.clip((noise(cv.rng, 60, 2) - 0.6) * 3, 0, 1) * 0.15)
    # substation at the end of the rows (right)
    cv.shape(lattice(0.86, 0.70, 0.16, wb=0.3, wt=0.2, n=3, lw=mw(0.009, 0.0035)), '#8a949e', bevel=0, shadow=0.15, outline=0.4,
             ow=mw(0.005, 0.002))
    cv.shape(rect(0.80, 0.62, 0.92, 0.72), '#8a929c', bevel=0.008, shadow=0.3)
    cv.mul(rects([(x, 0.64, x + mw(0.008, 0.004), 0.715) for x in np.arange(0.81, 0.915, mw(0.022, 0.012))]) * rect(0.80, 0.62, 0.92, 0.72), 0.35)
    for bx in (0.83, 0.86, 0.89):
        cv.shape(rect(bx - 0.006, 0.585, bx + 0.006, 0.62), '#f4f2ee', bevel=0, shadow=0, outline=0.45, ow=mw(0.005, 0.002))
    # rows of white containers, back to front
    rows = [(0.66, 0.045, 0.026, [(x, x + 0.11) for x in np.arange(XMIN + 0.02, 0.74, 0.135)]),
            (0.76, 0.07, 0.035, [(x, x + 0.17) for x in np.arange(XMIN + 0.04, 0.80, 0.205)]),
            (0.92, 0.11, 0.05, [(x, x + 0.25) for x in np.arange(XMIN + 0.07, XMAX, 0.30)])]
    for (base, h, d, xs) in rows:
        for (a, b) in xs:
            if b < XMIN - 0.05 or a > XMAX:
                continue
            container(cv, a, b, base, h, d, fans=2 if (b - a) < 0.2 else 3)
    return fin(cv, 'steel')


# ============================================================== 20. Dinorwig Power Station (World Wonder)
def hz_dinorwig_power_station():
    cv = Canvas(71320)
    cv.fill(vgrad('#56657a', '#cdd2d4', 0.0, 0.62))
    n = noise(cv.rng, 4, 4)
    cv.over('#e6eaec', np.clip((n - 0.5) * 2.2, 0, 1) * 0.5 * band(-1, 0.6))
    xs = XN[0, :]

    def g(c, w):
        return np.exp(-((xs - c) / w) ** 2)
    # far ridges of Snowdonia in the haze
    far = 0.50 - 0.16 * g(-0.10, 0.14) - 0.10 * g(1.18, 0.16) - 0.05 * g(0.25, 0.2) + (noise(cv.rng, 9, 2)[0, :] - 0.5) * 0.02
    fm = ndi.gaussian_filter((YN >= far[None, :]).astype(np.float32), 1.0)
    cv.over(vgrad('#8a96a6', '#a8b2bc', 0.3, 0.7), fm)
    # Elidir Fawr: bare slate summit, a notch with the upper dam
    prof = 0.66 - 0.48 * g(0.50, 0.30) - 0.30 * g(0.92, 0.12) + (noise(cv.rng, 14, 2)[0, :] - 0.5) * 0.018
    mtn = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 1.0)
    slate = '#5c626a'
    col = vgrad(lighten(slate, 0.15), darken(slate, 0.3), 0.18, 0.85) * (0.84 + 0.32 * noise(cv.rng, 18, 3)[..., None])
    lightside = np.clip(0.5 - (XN - 0.5) * 0.8, 0.2, 1.0)
    col = col * (0.85 + 0.25 * lightside[..., None])
    cv.over(np.clip(col, 0, 1), mtn)
    cv.over('#6f6a4a', mtn * np.clip((noise(cv.rng, 7, 3) - 0.55) * 3, 0, 1) * 0.35)
    KS.rock_wall(cv, mtn, '#6c737d', 3, size=mw(0.10, 0.045), tall=0.55, a=0.32, strata=0.8, turf='#707252', contrast=0.8)
    KS.rock_face(cv, mtn, 3, ribs=1.75, soft=0.02)
    cv.add('#d8dee4', np.clip(mtn - shift(mtn, 0.004, 0.006), 0, 1) * 0.22)
    # slate quarry terraces on the left flank
    terr = []
    for i, y in enumerate(np.arange(0.52, 0.80, mw(0.045, 0.03))):
        terr.append(((XMIN - 0.05, y + 0.02), (0.22 - i * 0.012, y - 0.01)))
    tm = lines(terr, mw(0.012, 0.005))
    qy = poly(KS.crest([(XMIN - 0.1, 0.560), (-0.10, 0.545), (0.02, 0.535), (0.11, 0.565), (0.170, 0.640), (0.165, 0.815), (XMIN - 0.1, 0.835)], 6, rough=0.12, b=5), soft=1.0) * mtn
    sp = mw(0.070, 0.042)
    ph = (YN - 0.500 + 0.050 * XN + 0.016 * (noise(np.random.default_rng(713201), 7, 2) - 0.5)) / sp
    fr = ph - np.floor(ph)
    cv.over('#565d68', qy * 0.80)
    KS.rock_wall(cv, qy, '#6a7180', 8, size=mw(0.05, 0.020), tall=1.9, a=0.75)
    cv.over('#969da6', qy * KS.step(0.02, 0.07, fr) * KS.step(0.27, 0.18, fr) * 0.85)                       # the benches, one above the other
    cv.mul(qy * KS.step(0.24, 0.32, fr) * KS.step(1.0, 0.35, fr), 0.55)
    cv.mul(np.clip(blur(qy, 0.012) - qy, 0, 1) * mtn, 0.5)
    # the upper reservoir behind its dam in the notch
    notch = rect(0.66, 0.338, 0.88, 0.45) * (1 - mtn)
    water = rect(0.66, 0.318, 0.88, 0.340) * (1 - shift(mtn, 0, 0.02))
    cv.shape(water, '#26385a', bevel=0, shadow=0, outline=0.3, grad=0)
    dam = union(notch, rect(0.66, 0.338, 0.88, 0.45) * mtn * (YN < 0.36))
    dam = dam * (XN > 0.66) * (XN < 0.88)
    cv.shape(np.clip(dam, 0, 1), vgrad('#e4e2da', '#b4b0a6', 0.34, 0.42), bevel=0.006, shadow=0.3, gloss=0.3, grad=0)
    cv.mul(rect(0.66, 0.336, 0.88, 0.336 + mw(0.008, 0.003)) * np.clip(dam * 3, 0, 1), 0.45)
    # Llyn Peris below
    cv.shape(band(0.828, 0.846), '#6a6862', bevel=0.004, shadow=0.15)
    lake = band(0.845, 1.01)
    cv.over(vgrad('#1e2c3c', '#0a1018', 0.845, 1.0), lake)
    cv.add('#4a5a6a', lake * np.clip((np.sin(YN * 260 + noise(cv.rng, 20, 2) * 6) - 0.65) * 2.5, 0, 1) * 0.3)
    # the cutaway: rock section around the lit machine hall
    hall = union(rect(0.20, 0.585, 0.80, 0.765), ell(0.50, 0.585, 0.30, 0.10) * band(-1, 0.586))
    rim = np.clip(ndi.grey_dilation(hall, size=(int(U * 0.05), int(U * 0.05))), 0, 1)
    cv.shape(rim, '#3a332c', bevel=0.01, shadow=0.3, gloss=0.1, outline=0.6)
    cv.mul(lines([((x, 0.44), (x + 0.06, 0.84)) for x in np.arange(0.1, 0.9, mw(0.03, 0.015))], mw(0.005, 0.002)) * sub(rim, hall), 0.35)
    cv.shape(hall, vgrad('#fff0b8', '#d8963c', 0.48, 0.77), bevel=0.012, depth=-1, shadow=0, gloss=0, outline=0.5)
    cv.add('#fff4c8', blur(hall, 0.04) * hall * 0.3)
    # shaft from the reservoir down to the hall, tailrace out to the lake
    for seg in (((0.77, 0.40), (0.70, 0.52)), ((0.32, 0.765), (0.29, 0.85))):
        cv.shape(lines([seg], mw(0.026, 0.012)), '#3a332c', bevel=0, shadow=0, outline=0.5)
        cv.shape(lines([seg], mw(0.012, 0.005)), '#4a7ab0', bevel=0, shadow=0, outline=0, grad=0)
    # crane rail and the six turbine-generators
    cv.mul(rect(0.21, 0.605, 0.79, 0.612), 0.45)
    cv.shape(rect(0.20, 0.74, 0.80, 0.765), '#8a7462', bevel=0.004, shadow=0, outline=0.3)
    for i in range(6):
        x = 0.26 + i * 0.096
        rx = 0.037
        gm = union(ell(x, 0.675, rx, rx * 0.9) * band(-1, 0.676), rect(x - rx, 0.675, x + rx, 0.745), ell(x, 0.745, rx, rx * 0.3))
        cv.shape(gm, cylf('#3a5a8c', x, 0, rx, 90, spec=0.4), bevel=0.01, gloss=0.5, shadow=0.35, grad=0, outline=0.6,
                 ow=mw(0.008, 0.003))
        cv.over('#e8c050', inter(gm, band(0.700, 0.712)) * 0.9)
        cv.shape(ell(x, 0.648, 0.012, 0.008), '#ffe080', bevel=0, shadow=0, gloss=0.5, outline=0.3, ow=mw(0.004, 0.0015))
    return fin(cv, 'gold', 'gold')

# ============================================================== 21. Powersat Assembly Yard (cislunar space building)
def hz_powersat_assembly_yard():
    cv = Canvas(71321)
    K.space(cv, '#060a1e', neb='#16224a', nstars=60)
    K.limb(cv, 'earth', 0.80, r=1.0)
    # the long open lattice frame, diagonal
    p0, p1 = (0.04, 0.60), (0.96, 0.30)
    ang = math.degrees(math.atan2(-(p1[1] - p0[1]), p1[0] - p0[0]))
    Lx, Ly = p1[0] - p0[0], p1[1] - p0[1]
    Ln = math.hypot(Lx, Ly)
    ux, uy = Lx / Ln, Ly / Ln
    nx, ny = uy, -ux
    hw = 0.04
    def P(t, s):
        return (p0[0] + ux * Ln * t + nx * hw * s, p0[1] + uy * Ln * t + ny * hw * s)
    # panels laid on the left part
    panel_m = polys([[P(t, -1.0), P(t + 0.075, -1.0), P(t + 0.075 - 0.02, -4.4), P(t - 0.02, -4.4)] for t in np.arange(0.04, 0.50, 0.08)] +
                    [[P(t, 1.0), P(t + 0.075, 1.0), P(t + 0.075 + 0.02, 3.6), P(t + 0.02, 3.6)] for t in np.arange(0.04, 0.42, 0.08)])
    cv.shape(panel_m, agrad('#2a50b8', '#0f2266', 40), bevel=0.006, gloss=0.5, shadow=0.3, outline=0.55, grad=0, ow=mw(0.007, 0.003))
    cv.add('#ffffff', panel_m * np.clip(1 - np.abs(XN - YN * 0.4 - 0.1) / 0.08, 0, 1) * 0.15)
    # truss
    lw = mw(0.012, 0.005)
    segs = [(P(0, -1), P(1, -1)), (P(0, 1), P(1, 1))]
    t = 0.0
    k = 0
    while t < 1.0:
        segs.append((P(t, -1 if k % 2 == 0 else 1), P(t + 0.04, 1 if k % 2 == 0 else -1)))
        t += 0.04
        k += 1
    cv.shape(lines(segs, lw), '#d4dbe4', bevel=0, shadow=0.3, outline=0.5, ow=mw(0.006, 0.0025))
    # a panel in the grip of two robot arms
    bx, by = P(0.58, -2.8)
    held = rot(rect(bx - 0.045, by - 0.04, bx + 0.045, by + 0.04), ang, bx, by)
    cv.shape(held, '#2448a8', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.55)
    for (base_t, s_) in ((0.50, -1), (0.66, -1)):
        a0 = P(base_t, s_)
        el = (a0[0] + (0.04 if base_t > 0.6 else -0.02), a0[1] - 0.10)
        hand = (bx + (0.035 if base_t > 0.6 else -0.035), by + 0.02)
        cv.shape(lines([(a0, el), (el, hand)], mw(0.018, 0.007)), '#f0c040', bevel=0.004, gloss=0.4, shadow=0.25, outline=0.5)
        cv.shape(ell(el[0], el[1], mw(0.014, 0.006)), '#5a6068', bevel=0, shadow=0, outline=0.4)
    # the transmitter dish, half assembled, at the right end
    dx, dy = P(0.90, 3.4)
    R, kk = 0.14, 0.6
    def E(a, rr=1.0):
        return (dx + R * rr * math.cos(math.radians(a)), dy + R * kk * rr * math.sin(math.radians(a)))
    ribs = lines([((dx, dy), E(a)) for a in range(0, 360, 30)], mw(0.009, 0.0035))
    cv.shape(union(ribs, ring(dx, dy, R, R * kk, mw(0.012, 0.005))), '#c8d0da', bevel=0, shadow=0.2, outline=0.5,
             ow=mw(0.006, 0.0025))
    pm = Z()
    for a0 in range(150, 360, 30):
        pm = union(pm, poly([(dx, dy)] + [E(a) for a in np.linspace(a0 + 1, a0 + 29, 8)]))
    cv.shape(pm, rgrad(dx - 0.04, dy - 0.03, R * 1.2, '#ffffff', '#8a94a2'), bevel=0.004, gloss=0.4, shadow=0.25, outline=0.5,
             grad=0, ow=mw(0.006, 0.0025))
    cv.shape(line([(dx, dy), (dx + 0.01, dy - 0.10)], mw(0.012, 0.005)), '#8a929c', bevel=0, shadow=0.2, outline=0.4)
    cv.shape(ell(dx + 0.01, dy - 0.10, mw(0.018, 0.008)), '#f0c040', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    return fin(cv, 'steel')


ICONS = {
    'hz_tech_atmospheric_engine': hz_tech_atmospheric_engine,
    'hz_tech_voltaic_pile': hz_tech_voltaic_pile,
    'hz_tech_electromagnetism': hz_tech_electromagnetism,
    'hz_tech_alternating_current': hz_tech_alternating_current,
    'hz_tech_lithium_ion_batteries': hz_tech_lithium_ion_batteries,
    'hz_tech_grid_storage': hz_tech_grid_storage,
    'hz_tech_orbital_solar_power': hz_tech_orbital_solar_power,
    'hz_engine_house': hz_engine_house,
    'hz_dudley_castle_engine': hz_dudley_castle_engine,
    'hz_electroplating_works': hz_electroplating_works,
    'hz_royal_institution': hz_royal_institution,
    'hz_dynamo_works': hz_dynamo_works,
    'hz_electrical_laboratory': hz_electrical_laboratory,
    'hz_substation': hz_substation,
    'hz_adams_power_plant': hz_adams_power_plant,
    'hz_institution_of_electrical_engineers': hz_institution_of_electrical_engineers,
    'hz_battery_cell_plant': hz_battery_cell_plant,
    'hz_battery_recycling_plant': hz_battery_recycling_plant,
    'hz_battery_storage_farm': hz_battery_storage_farm,
    'hz_dinorwig_power_station': hz_dinorwig_power_station,
    'hz_powersat_assembly_yard': hz_powersat_assembly_yard,
}

SPLASH = ['hz_dudley_castle_engine', 'hz_royal_institution', 'hz_adams_power_plant',
          'hz_institution_of_electrical_engineers', 'hz_dinorwig_power_station']

if __name__ == '__main__':
    from sheet import run
    keys = None
    if MODE == 'splash' and len(sys.argv) <= 1:
        keys = SPLASH
    run('icons_r7_te', 'r7_te', keys=keys, procs=6)
