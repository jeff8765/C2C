"""Completion splashes (720x480) for the 26 FutureBuildings space-age wonders that had none.

Scene id = building type in lower case without 'building_'. Composed for the wide format.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import paint as P
from paint import *
import kit as K
import kit_extra as X

ICONS = {}


def scene(f):
    ICONS[f.__name__] = f
    return f


# ----------------------------------------------------------------- helpers
def rp(pts, a, cx, cy):
    """Rotate points a degrees CLOCKWISE on screen about (cx, cy)."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def epts(cx, cy, rx, ry, a0=0, a1=360, n=60, tilt=0):
    """Points on an elliptical arc (degrees clockwise from +x); ellipse tilted `tilt` degrees clockwise."""
    pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
           for i in range(n + 1)]
    return rp(pts, tilt, cx, cy) if tilt else pts


def lines(segs, w, soft=0.6):
    """One mask holding many polylines."""
    im, d = P._new()
    for pts in segs:
        d.line(P._p(pts), fill=255, width=max(1, int(round(w * P.U))), joint='curve')
    return P._arr(im, soft)


def dotm(pts, r, soft=1.0):
    """One mask holding many dots."""
    im, d = P._new()
    for (x, y) in pts:
        d.ellipse([P._px(x - r), (y - r) * P.U, P._px(x + r), (y + r) * P.U], fill=255)
    return P._arr(im, soft)


def polys(plist, soft=0.6):
    """One mask holding many polygons."""
    im, d = P._new()
    for pts in plist:
        d.polygon(P._p(pts), fill=255)
    return P._arr(im, soft)


def glowline(cv, pts, col, w=0.005, glow=0.014, a=0.8):
    m = line(pts, w, soft=1.2)
    cv.add(col, np.clip(blur(m, glow) * 2.5, 0, 1) * 0.6)
    cv.add(lighten(col, 0.5), m * a)


def lamps(cv, pts, col='#ffe9a0', r=0.006, glow=0.016):
    m = dotm(pts, r)
    cv.add(col, np.clip(blur(m, glow) * 3.0, 0, 1) * 0.8)
    cv.add(lighten(col, 0.6), m)


def flare(cv, x, y, r, col='#fff4d0', rays=1.0):
    """Sun / bright star with a soft halo and cross rays."""
    d = np.hypot(XN - x, YN - y)
    cv.add(col, np.clip(1 - d / (r * 7), 0, 1) ** 2.2 * 0.85)
    cv.add('#ffffff', np.clip(1.25 - d / r, 0, 1))
    if rays:
        m = union(line([(x - r * 9, y), (x + r * 9, y)], r * 0.16, soft=2.0), line([(x, y - r * 6), (x, y + r * 6)], r * 0.16, soft=2.0))
        cv.add(col, np.clip(blur(m, r * 0.12) * 1.5, 0, 1) * np.clip(1 - d / (r * 9), 0, 1) * 0.7 * rays)


def truss(x0, y0, x1, y1, w, n=8, lw=0.005):
    """Mask of a lattice girder from (x0, y0) to (x1, y1), width w, n bays."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    segs = [[(x0 + nx, y0 + ny), (x1 + nx, y1 + ny)], [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny)]]
    for i in range(n + 1):
        t = i / float(n)
        px, py = x0 + dx * t, y0 + dy * t
        segs.append([(px + nx, py + ny), (px - nx, py - ny)])
        if i < n:
            s = 1 if i % 2 == 0 else -1
            segs.append([(px + s * nx, py + s * ny), (px + dx / n - s * nx, py + dy / n - s * ny)])
    return lines(segs, lw)


def panel(cv, cx, cy, w, h, a=0, col='#2a4fb3', nx=6, ny=2):
    """Solar panel: rotated rectangle with cell grid."""
    pm = poly(rp([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], a, cx, cy))
    cv.shape(pm, col, bevel=0.008, gloss=0.5, shadow=0.25)
    segs = [rp([(cx - w / 2 + w * i / nx, cy - h / 2), (cx - w / 2 + w * i / nx, cy + h / 2)], a, cx, cy) for i in range(1, nx)]
    segs += [rp([(cx - w / 2, cy - h / 2 + h * j / ny), (cx + w / 2, cy - h / 2 + h * j / ny)], a, cx, cy) for j in range(1, ny)]
    cv.over(lighten(col, 0.45), lines(segs, 0.003) * pm * 0.7)


def craft(cv, cx, cy, s, a=0, hull=K.HULL, trim='#e0a030', flame='#7fe0ff'):
    """Small spacecraft, nose along angle a (degrees clockwise from +x)."""
    q = lambda pts: poly(rp([(cx + px * s, cy + py * s) for px, py in pts], a, cx, cy))
    if flame:
        f = q([(-0.5, -0.08), (-1.05, 0.0), (-0.5, 0.08)])
        cv.glow(f, flame, s * 0.1, 1.5)
        cv.add(lighten(flame, 0.6), blur(f, s * 0.015) * 0.9)
    cv.shape(q([(-0.5, -0.13), (0.15, -0.13), (0.5, 0.0), (0.15, 0.13), (-0.5, 0.13)]), hull, bevel=s * 0.05, gloss=0.5)
    cv.flat(q([(-0.22, -0.13), (-0.05, -0.13), (-0.05, 0.13), (-0.22, 0.13)]), trim, 0.9)
    cv.shape(q([(-0.6, -0.1), (-0.48, -0.07), (-0.48, 0.07), (-0.6, 0.1)]), K.SLATE, bevel=0.004, shadow=0)


def globe(cv, cx, cy, r, base, land=None, cloud='#ffffff', atmo='#6fb6ff', light=(-0.4, -0.75), scale=2.5, thr=0.52, night=0.15):
    """Large lit sphere (close-up planet / limb) with noise continents, cloud wisps and an atmosphere rim. Returns its mask."""
    disc = ell(cx, cy, r, soft=1.5)
    col = full3(base)
    if land is not None:
        lm = np.clip((noise(cv.rng, scale, 4) - thr) * 9, 0, 1)[..., None]
        col = col * (1 - lm) + C(land) * lm * (0.75 + 0.5 * noise(cv.rng, scale * 5, 2)[..., None])
    if cloud is not None:
        cm = np.clip((noise(cv.rng, scale * 2, 4) - 0.56) * 4, 0, 1)[..., None] * 0.8
        col = col * (1 - cm) + C(cloud) * cm
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lam = np.clip(dx * light[0] + dy * light[1] + dz * 0.6, 0, 1.25)
    if atmo is not None:
        cv.add(atmo, np.clip(blur(disc, 0.018), 0, 1) * 0.55)
    cv.over(np.clip(col * (night + lam)[..., None], 0, 1), disc)
    if atmo is not None:
        rim = np.clip(disc - ell(cx, cy, r - 0.012, soft=5.0), 0, 1)
        cv.add(lighten(atmo, 0.3), rim * np.clip(lam * 1.5, 0.15, 1) * 0.8)
    return disc


# ----------------------------------------------------------------- scenes
@scene
def fb10_cislunar_approach_control():
    cv = Canvas(4101)
    K.space(cv, '#04101f', neb='#0f3a52', nstars=50)
    K.planet(cv, -0.13, 0.14, 0.045, 'moon')
    ex, ey, er = 0.95, 0.60, 0.33
    lanes = [(1.28, 0.36), (1.62, 0.50), (2.0, 0.66)]
    for k, f in lanes:                                    # far halves of the traffic lanes
        cv.add('#4fd8ff', dotm(epts(ex, ey, er * k, er * f, 180, 360, 44, tilt=-16), 0.004) * 0.6)
    cv.add('#4fa8ff', np.clip(blur(ell(ex, ey, er), 0.02), 0, 1) * 0.45)
    disc = ell(ex, ey, er, soft=1.2)                      # night side of Earth with city lights
    cv.over(rgrad(ex - er * 0.7, ey - er * 0.7, er * 1.9, '#1a3f6e', '#040a16'), disc)
    cont = np.clip((noise(cv.rng, 3, 4) - 0.5) * 7, 0, 1)
    cv.add('#ffc45a', cont * np.clip((noise(cv.rng, 46, 2) - 0.56) * 9, 0, 1) * disc * 0.95)
    cv.add('#9fd8ff', np.clip(disc - ell(ex + 0.025, ey + 0.025, er * 0.985, soft=5.0), 0, 1) * 0.9)
    tx, ty = 0.06, 0.27
    sweep = poly([(tx, ty)] + epts(tx, ty, 1.0, 1.0, 4, 26, 8))       # radar sweep towards the lanes
    cv.add('#4fd8ff', sweep * np.clip(1 - np.hypot(XN - tx, YN - ty) / 1.0, 0, 1) * 0.16)
    for i, (k, f) in enumerate(lanes):                    # near halves, ships holding their slots
        pts = epts(ex, ey, er * k, er * f, 0, 180, 44, tilt=-16)
        cv.add('#4fd8ff', dotm(pts, 0.005) * 0.85)
        lamps(cv, pts[4 + 3 * i::9], '#ffd27a', 0.008)
    craft(cv, 0.47, 0.83, 0.15, a=-8)
    # the control tower station
    cv.shape(truss(tx, 0.44, tx, 1.03, 0.05, 9), K.STEEL, bevel=0.003, shadow=0.2, outline=0.4, ow=0.006)
    cv.shape(truss(tx - 0.2, 0.66, tx + 0.2, 0.66, 0.03, 8), K.STEEL, bevel=0.003, shadow=0.2, outline=0.4, ow=0.006)
    craft(cv, tx + 0.26, 0.66, 0.11, a=180, flame=None)
    craft(cv, tx - 0.25, 0.66, 0.11, a=0, flame=None, trim='#5ac8ff')
    cv.shape(poly([(tx - 0.03, 0.40), (tx + 0.03, 0.40), (tx + 0.045, 0.47), (tx - 0.045, 0.47)]), K.SLATE, bevel=0.01)
    cv.shape(poly([(tx - 0.16, 0.30), (tx + 0.16, 0.30), (tx + 0.115, 0.41), (tx - 0.115, 0.41)]), K.HULL, bevel=0.016, gloss=0.5)
    win = poly([(tx - 0.143, 0.318), (tx + 0.143, 0.318), (tx + 0.122, 0.372), (tx - 0.122, 0.372)])
    cv.glow(win, '#7fe0ff', 0.03, 0.4)
    cv.shape(win, vgrad('#d8fbff', '#2f9ad0', 0.31, 0.38), bevel=0.006, shadow=0, outline=0.5, gloss=0.6)
    cv.mul(lines([[(tx + d, 0.318), (tx + d * 0.86, 0.372)] for d in (-0.095, -0.048, 0, 0.048, 0.095)], 0.005) * win, 0.65)
    cv.shape(rect(tx - 0.17, 0.283, tx + 0.17, 0.305), K.STEEL, bevel=0.006)
    K.dome(cv, tx, 0.285, 0.06, 0.035, K.HULL, finial=None)
    X.dish(cv, tx + 0.10, 0.287, 0.17, ang=32)
    K.mast(cv, tx - 0.10, 0.287, 0.17)
    return fin(cv, 'silver', 'silver')


@scene
def fb10_skyhook_terminus():
    cv = Canvas(4102)
    K.space(cv, '#0a1230', neb='#2a2a6a', nstars=60)
    sx, sy = 1.04, 0.795                                   # sunrise on the limb
    globe(cv, 0.5, 2.92, 2.15, '#1f5fae', land='#3f7a3c', atmo='#7fb8ff', light=(0.5, -0.65), scale=1.6)
    cv.add('#ff9a4a', np.clip(1 - np.hypot(XN - sx, (YN - sy) * 2.6) / 0.95, 0, 1) ** 2 * 0.7)
    flare(cv, sx, sy, 0.03, '#ffe2b0')
    ax, ay, hx, hy = -0.12, 0.845, 0.56, 0.37              # lower tip, hub
    bx, by = 2 * hx - ax, 2 * hy - ay
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    ang = math.degrees(math.atan2(uy, ux))
    for da in (9, 6, 3):                                   # ghost positions: the tether tumbles end over end
        cv.add('#bfe0ff', line(rp([(ax, ay), (bx, by)], -da, hx, hy), 0.004, soft=2.0) * (0.22 - 0.02 * da))
    ringm = rot(ring(hx, hy, 0.19, 0.06, 0.032), -(ang + 90), hx, hy)
    hp = (((XN - hx) * ux + (YN - hy) * uy) > 0).astype(np.float32)
    rpts = epts(hx, hy, 0.19, 0.06, 0, 360, 12, tilt=ang + 90)[:-1]
    spk = lambda ps: lines([[p, (p[0] + 0.085 * ux, p[1] + 0.085 * uy)] for p in ps], 0.014)
    cv.shape(union(ringm * hp, spk(rpts[7:12])), '#b9c4d0', bevel=0.008, shadow=0.2)       # far half of the docking crown
    cv.shape(line([(ax, ay), (bx, by)], 0.009), '#eef2f8', bevel=0.003, shadow=0.2, outline=0.5, ow=0.006, gloss=0.8)
    cv.shape(lines([[(hx, hy), p] for p in rpts[::2]], 0.008), K.SLATE, bevel=0.003, shadow=0, outline=0.3, ow=0.005)
    cv.shape(ell(hx, hy, 0.07), '#e9c45a', bevel=0.04, depth=1.5, gloss=0.7)
    cv.flat(rot(rect(hx - 0.07, hy - 0.012, hx + 0.07, hy + 0.012), -(ang + 90), hx, hy) * ell(hx, hy, 0.07), '#8a5a1c', 0.7)
    cv.shape(union(ringm * (1 - hp), spk(rpts[1:6])), K.HULL, bevel=0.012, gloss=0.6)        # near half, crown points
    lamps(cv, epts(hx, hy, 0.19, 0.06, 10, 170, 8, tilt=ang + 90), '#ffe9a0', 0.006)
    cv.shape(ring(ax, ay, 0.016, 0.016, 0.007), '#ffcf5a', bevel=0.003, shadow=0, gloss=0.8)   # grapple at the tip
    craft(cv, ax + 0.085, ay + 0.035, 0.2, a=-14, flame='#ffb05a')                         # the lifter matching the tip
    return fin(cv, 'gold', 'gold')


@scene
def fb10_halo_orbit_observatory():
    cv = Canvas(4103)
    K.space(cv, '#0b0722', neb='#3a1c5e', neb2='#1c2a6e', nstars=90)
    for _ in range(16):                                    # the deep field: faint galaxies
        x, y, s = -0.2 + 1.4 * cv.rng.random(), 0.04 + 0.45 * cv.rng.random(), 0.012 + 0.02 * cv.rng.random()
        g = rot(ell(x, y, s, s * 0.4, soft=3.0), 180 * cv.rng.random(), x, y)
        cv.add(['#ffd9b0', '#bfd0ff', '#ffc0e0'][int(cv.rng.integers(0, 3))], g * 0.5 + ell(x, y, s * 0.2, soft=1.5) * 0.6)
    flare(cv, 0.40, 1.07, 0.06, '#ffd9a0', rays=0)         # the Sun, forever hidden beneath the shade
    K.planet(cv, -0.19, 0.92, 0.017, 'earth')
    kite = [(-0.21, 0.765), (0.42, 0.60), (1.05, 0.735), (0.40, 0.955)]
    for i in range(4, -1, -1):                             # five-layer sunshade
        m = poly([(x, y + 0.017 * i) for x, y in kite])
        col = agrad('#e4dcf2', '#6a5a8e', 20) if i == 0 else mix('#c9b8d8', '#f0c070', i / 4.0)
        cv.shape(m, col, bevel=0.01, shadow=0.25 if i == 4 else 0, outline=0.45, gloss=0.3)
    cv.mul(lines([[(0.41, 0.775), p] for p in kite], 0.004) * m, 0.25)
    cv.shape(poly([(0.36, 0.80), (0.46, 0.80), (0.44, 0.58), (0.38, 0.58)]), K.SLATE, bevel=0.012)
    mx, my, a = 0.41, 0.33, 0.042
    hexes = []
    for q in range(-3, 4):
        for r in range(-3, 4):
            if abs(q + r) <= 3 and (q, r) != (0, 0):
                cx, cy = mx + 1.5 * a * q * 0.86, my + math.sqrt(3) * a * (r + q / 2.0)
                hexes.append([(cx + 0.9 * a * 0.86 * math.cos(k * math.pi / 3), cy + 0.9 * a * math.sin(k * math.pi / 3)) for k in range(6)])
    cv.shape(ell(mx, my, 0.215, 0.27), '#3a3550', bevel=0.02)
    hm = polys(hexes)
    cv.shape(hm, agrad('#fff0b0', '#c98a2a', 60), bevel=0.01, depth=1.2, gloss=0.9, shadow=0, outline=0.3, ow=0.004)
    cv.add('#ffffff', hm * np.clip(1 - np.abs((XN - mx) + (YN - my) + 0.06) / 0.07, 0, 1) * 0.3)
    sxy = (mx + 0.27, my - 0.07)                           # secondary mirror on its tripod
    cv.shape(lines([[(mx + 0.02, my - 0.25), sxy], [(mx + 0.17, my + 0.07), sxy], [(mx + 0.02, my + 0.25), sxy]], 0.007),
             K.SLATE, bevel=0.003, shadow=0.15, outline=0.4, ow=0.005)
    cv.shape(ell(sxy[0], sxy[1], 0.022, 0.03), '#ffe9a0', bevel=0.012, gloss=0.9)
    return fin(cv, 'silver', 'silver')


@scene
def fb10_lagrange_concord():
    cv = Canvas(4104)
    K.space(cv, '#070d2a', neb='#1c2f6e', nstars=70)
    e, m = (-0.1, 0.46), (0.98, 0.46)
    # equipotential contours of the two gravities; they cross at the balance point
    phi = 1.0 / (np.hypot(XN - e[0], YN - e[1]) + 0.02) + 0.6 / (np.hypot(XN - m[0], YN - m[1]) + 0.02)
    t = np.log(phi) * 7.0
    gy, gx = np.gradient(t)
    g = np.hypot(gx, gy) + 1e-6
    cv.add('#7fb0ff', np.clip(1.6 - np.abs((t % 1.0) - 0.5) / g / (0.0016 * P.U), 0, 1) * 0.26)
    row = t[int(0.46 * (P.U - 1)), :]
    ts = row[(XN[0] > 0.2) & (XN[0] < 0.8)].min()
    cv.add('#ffd98a', np.clip(1.8 - np.abs(t - ts) / g / (0.0022 * P.U), 0, 1) * 0.55)
    K.planet(cv, e[0], e[1], 0.105, 'earth')
    K.planet(cv, m[0], m[1], 0.06, 'moon')
    cx, by = 0.5, 0.66                                     # the hall: a rotunda on a disc at the balance point
    cv.glow(ell(cx, 0.5, 0.2, 0.16), '#ffe2a0', 0.08, 0.5)
    hab = ring(cx, by + 0.012, 0.40, 0.085, 0.024)
    cv.shape(hab * band(-1, by + 0.012), '#aeb8c6', bevel=0.008, shadow=0.2)
    cv.shape(poly([(cx - 0.2, by + 0.02), (cx + 0.2, by + 0.02), (cx + 0.05, by + 0.2), (cx - 0.05, by + 0.2)]), K.SLATE, bevel=0.02)
    cv.shape(lines([[(cx - 0.4, by + 0.012), (cx + 0.4, by + 0.012)]], 0.01), K.STEEL, bevel=0.003, shadow=0, outline=0.3)
    cv.shape(ell(cx, by + 0.012, 0.27, 0.05), K.HULL, bevel=0.016, gloss=0.5)
    cv.shape(rect(cx - 0.19, by - 0.2, cx + 0.19, by + 0.004), vgrad('#fff3c8', '#e09a3a', by - 0.2, by), bevel=0, shadow=0, outline=0.3)
    K.columns(cv, cx - 0.2, cx + 0.2, by - 0.205, by + 0.004, 9, K.MARBLE)
    cv.shape(rect(cx - 0.215, by - 0.245, cx + 0.215, by - 0.2), K.MARBLE, bevel=0.01)
    K.dome(cv, cx, by - 0.242, 0.19, 0.17, '#e9c45a', ribs=6)
    cv.shape(hab * band(by + 0.012, 2), K.HULL, bevel=0.01, gloss=0.6)
    lamps(cv, epts(cx, by + 0.012, 0.40, 0.085, 15, 165, 10), '#ffe9a0', 0.006)
    return fin(cv, 'gold', 'gold')


if __name__ == '__main__':
    from sheet import run
    run('icons_fbs', 'fbs', procs=6)
