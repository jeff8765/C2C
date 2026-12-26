"""Completion splashes (720x480) for the remaining 22 FutureBuildings space-age wonders (continues icons_fbs.py).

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


# ----------------------------------------------------------------- helpers (shared with icons_fbs.py)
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


def sphere_col(cv, cx, cy, r, colarr, light=(-0.5, -0.65), amb=0.25, soft=1.2):
    """Paint a per-pixel colour array (H x W x 3) onto a lit sphere; returns the disc mask."""
    disc = ell(cx, cy, r, soft=soft)
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lam = np.clip(dx * light[0] + dy * light[1] + dz * 0.6, 0, 1.3)
    cv.over(np.clip(colarr * (amb + lam)[..., None], 0, 1), disc)
    return disc


def shard_pts(rng, x, y, s):
    """Irregular debris fragment outline."""
    n = int(rng.integers(4, 7))
    a0 = rng.random() * 6.283
    return [(x + s * (0.5 + 0.6 * rng.random()) * math.cos(a0 + 6.283 * i / n), y + s * (0.5 + 0.6 * rng.random()) * math.sin(a0 + 6.283 * i / n))
            for i in range(n)]


# ----------------------------------------------------------------- scenes
def fb10_clarke_orbital_ring():
    cv = Canvas(4201)
    K.space(cv, '#060c22', neb='#1a2a5a', nstars=70)
    flare(cv, -0.17, 0.10, 0.035, '#fff0c8')
    ex, ey, er = 0.5, 0.55, 0.26
    R, k, tl = (0.70 if WIDE else 0.45), 0.21, -7
    back = line(epts(ex, ey, R, R * k, 180, 360, 80, tilt=tl), 0.02)
    cv.shape(back, '#a8946a', bevel=0.006, shadow=0, outline=0.4, gloss=0.3)
    globe(cv, ex, ey, er, '#1f5fae', land='#4f8a3c', atmo='#7fb8ff', light=(-0.6, -0.55), scale=3.2)
    eq = epts(ex, ey, er, er * k, 0, 180, 80, tilt=tl)
    cv.add('#ffe9a0', line(eq, 0.003, soft=1.5) * ell(ex, ey, er) * 0.25)           # the ring's cities along the equator
    front = epts(ex, ey, R, R * k, 0, 180, 80, tilt=tl)
    tw = [[front[i], eq[i]] for i in range(5, 80, 7)]                                # towers lowered to the ground
    cv.shape(lines(tw, 0.008), K.STEEL, bevel=0.003, shadow=0.15, outline=0.45, ow=0.005, gloss=0.6)
    lamps(cv, [(a[0] * 0.55 + b[0] * 0.45, a[1] * 0.55 + b[1] * 0.45) for a, b in tw], '#ffd27a', 0.006)
    fm = line(front, 0.03)
    cv.glow(fm, '#9fe8ff', 0.025, 0.5)
    cv.shape(fm, hgrad('#fff2c8', '#c9922c', ex - R, ex + R), bevel=0.012, gloss=0.8)
    cv.add('#bff4ff', line(epts(ex, ey, R, R * k, 0, 180, 80, tilt=tl), 0.006, soft=1.5) * 0.8)   # the spinning rotor
    lamps(cv, front[3:80:6], '#ffffff', 0.005)
    return fin(cv, 'gold', 'gold')


ICONS['fb10_clarke_orbital_ring'] = fb10_clarke_orbital_ring


def sentinel(cv, cx, cy, s, beam_from=None):
    """Polar sun-watcher: red-hot sunward shield below, cold detector stack above."""
    if beam_from:
        X.beam(cv, beam_from[0], beam_from[1], cx, cy - s * 0.48, '#7fe0ff', w=0.004 + s * 0.006, strength=0.8)
    cv.glow(ell(cx, cy + s * 0.05, s * 0.55, s * 0.14), '#ff4a1a', s * 0.12, 0.8)
    for sx in (-1, 1):
        cv.shape(poly([(cx + sx * s * 0.06, cy - s * 0.25), (cx + sx * s * 0.42, cy - s * 0.46), (cx + sx * s * 0.45, cy - s * 0.40),
                       (cx + sx * s * 0.07, cy - s * 0.17)]), '#5f6f86', bevel=0.006, shadow=0.15)
    cv.shape(rrect(cx - s * 0.08, cy - s * 0.44, cx + s * 0.08, cy - s * 0.02, s * 0.03), K.HULL, bevel=s * 0.03, gloss=0.6)
    cv.flat(band(cy - s * 0.30, cy - s * 0.26) * rect(cx - s * 0.08, 0, cx + s * 0.08, 1), '#e0a030', 0.9)
    cv.glow(ell(cx, cy - s * 0.47, s * 0.07, s * 0.035), '#9fe8ff', s * 0.08, 0.9)
    cv.shape(ell(cx, cy - s * 0.47, s * 0.07, s * 0.035), '#dff8ff', bevel=s * 0.02, gloss=0.9)
    cv.shape(ell(cx, cy, s * 0.5, s * 0.11), vgrad('#3a2228', '#ff6a2a', cy - s * 0.11, cy + s * 0.11), bevel=s * 0.04, gloss=0.3)
    cv.add('#ffb050', ell(cx, cy + s * 0.05, s * 0.42, s * 0.05, soft=4.0) * 0.6)


def fb10_solar_polar_sentinels():
    cv = Canvas(4202)
    K.space(cv, '#160408', neb='#40100c', nstars=55)
    sx, sy, sr = 0.5, 1.42, 0.82
    d = np.hypot(XN - sx, YN - sy)
    cv.add('#ff7a2a', np.clip(1 - (d - sr) / 0.45, 0, 1) ** 2.5 * 0.85)
    ang = np.arctan2(XN - sx, sy - YN)                                                  # 0 = straight up over the pole
    plume = (0.5 + 0.5 * np.cos(ang * 70)) ** 3 * np.exp(-(ang / 0.28) ** 2) * np.clip(1 - (d - sr) / 0.75, 0, 1) * (d > sr)
    cv.add('#ffd9a0', plume * 0.55)
    loops = []
    for a in (-0.62, -0.45, 0.5, 0.68):                                                # closed loops at low latitude
        px, py = sx + sr * math.sin(a), sy - sr * math.cos(a)
        loops.append(rp(epts(px, py, 0.05, 0.075, 180, 360, 30), math.degrees(a), px, py))
    cv.add('#ffcf7a', np.clip(blur(lines(loops, 0.006), 0.006) * 2, 0, 1) * 0.8)
    disc = ell(sx, sy, sr, soft=1.2)
    tex = noise(cv.rng, 34, 3)[..., None]
    col = full3('#e8641a') * (1 - tex) + C('#ffe28a') * tex
    dz = np.sqrt(np.clip(1 - ((XN - sx) ** 2 + (YN - sy) ** 2) / sr ** 2, 0, 1))
    cv.over(np.clip(col * (0.55 + 0.6 * dz)[..., None], 0, 1), disc)
    cv.add('#ffffff', ell(sx, sy - sr, 0.16, 0.035, soft=8.0) * 0.35)
    cv.add('#ffcf7a', lines(loops, 0.004) * 0.6)
    if WIDE:
        sentinel(cv, -0.06, 0.40, 0.24, beam_from=(0.2, -0.05))
        sentinel(cv, 1.07, 0.37, 0.26, beam_from=(0.8, -0.05))
    sentinel(cv, 0.5, 0.38, 0.52, beam_from=(0.9, -0.05))
    return fin(cv, 'gold', 'gold')


ICONS['fb10_solar_polar_sentinels'] = fb10_solar_polar_sentinels


def fb10_free_fall_olympiad():
    cv = Canvas(4203)
    K.space(cv, '#0a0a24', neb='#4a1a5a', neb2='#123a6a', nstars=80)
    cx, cy, r = 0.5, 0.5, 0.40
    sph = ell(cx, cy, r)
    cv.glow(sph, '#7fd8ff', 0.05, 0.4)
    cv.over(rgrad(cx - 0.1, cy - 0.12, r * 1.3, '#2f7f9f', '#0a1f3a'), sph)
    gm = union(*[ring(cx, cy, r * t, r, 0.003) for t in (0.35, 0.7)], *[ring(cx, cy + r * u, r * math.sqrt(1 - u * u), r * 0.06, 0.003) for u in (-0.6, -0.3, 0.3, 0.6)])
    cv.add('#9fe8ff', gm * sph * 0.22)
    gal = ring(cx, cy + 0.02, r * 0.98, r * 0.24, 0.045) * sph
    cv.shape(gal * band(-1, cy + 0.02), '#4a5a7a', bevel=0.01, shadow=0, outline=0.3)
    crowd = dotm([(cx + r * 0.96 * math.cos(math.radians(a)), cy + 0.02 + r * 0.235 * math.sin(math.radians(a))) for a in range(186, 356, 4)], 0.006)
    cv.add('#ffd27a', crowd * 0.7)
    teth = line([(0.60, 0.35), (0.76, 0.43)], 0.005)
    cv.shape(teth, '#f2f2f2', bevel=0, shadow=0, outline=0.3, ow=0.004)
    for (x, y, a, s, c) in ((0.33, 0.33, 35, 0.2, '#e04a3a'), (0.60, 0.35, -120, 0.18, '#f0c040'), (0.78, 0.44, 70, 0.17, '#3a7ae0'),
                            (0.45, 0.62, 110, 0.19, '#3ac080'), (0.26, 0.55, -60, 0.14, '#e070c0')):
        m = rot(X.figure(x, y + s * 0.5, s, arm='up', robe=False), a, x, y)
        cv.shape(m, c, bevel=0.01, gloss=0.6, shadow=0.25)
        cv.shape(rot(ell(x, y - s * 0.4, s * 0.075, s * 0.05), a, x, y), '#dff8ff', bevel=0.004, shadow=0, outline=0.3, gloss=0.9)
    cv.shape(gal * band(cy + 0.02, 2), '#8fa0be', bevel=0.012, gloss=0.4)
    cv.add('#ffe9a0', dotm([(cx + r * 0.97 * math.cos(math.radians(a)), cy + 0.02 + r * 0.24 * math.sin(math.radians(a))) for a in range(8, 175, 7)], 0.007) * 0.9)
    for py in (cy - r - 0.01, cy + r + 0.01):
        cv.shape(rrect(cx - 0.05, py - 0.03, cx + 0.05, py + 0.03, 0.012), K.HULL, bevel=0.015, gloss=0.5)
    cv.shape(ring(cx, cy, r, r, 0.012), '#cfefff', bevel=0.005, shadow=0.2, outline=0.4, gloss=0.8)
    cv.add('#ffffff', inter(ring(cx, cy, r * 0.9, r * 0.9, 0.02), ell(cx - r * 0.6, cy - r * 0.6, r * 0.55)) * 0.35)
    if WIDE:
        for (x, y, a, t) in ((-0.12, 0.25, 15, '#e04a3a'), (1.13, 0.72, 195, '#3a7ae0'), (1.05, 0.2, 160, '#f0c040')):
            craft(cv, x, y, 0.14, a=a, trim=t)
    return fin(cv, 'gold', 'gold')


ICONS['fb10_free_fall_olympiad'] = fb10_free_fall_olympiad


def fb10_van_allen_sanctuary():
    cv = Canvas(4205)
    K.space(cv, '#04071a', neb='#1a0f40', nstars=70)
    ex, ey, er = 0.5, 0.52, 0.085
    hx, hy, hr = ex + 0.25, ey + 0.005, 0.07
    shock = [(ex - 0.42 + 0.9 * (y - ey) ** 2, y) for y in np.linspace(-0.05, 1.05, 40)]
    streaks = [[(XMIN - 0.05, y), (ex - 0.42 + 0.9 * (y - ey) ** 2 - 0.01, y)] for y in np.linspace(0.02, 0.98, 23)]
    cv.add('#ffb04a', lines(streaks, 0.003, soft=1.5) * 0.35)
    cv.add('#ffb04a', np.clip(blur(line(shock, 0.01), 0.012) * 2, 0, 1) * 0.5)
    dx, dy = XN - ex, YN - ey
    rr = np.hypot(dx, dy) + 1e-6
    cl = np.abs(dx) / rr
    L = rr / np.maximum(cl ** 2, 1e-3)
    tex = 0.6 + 0.8 * noise(cv.rng, 40, 2)
    hole = ell(hx, hy, hr, soft=3.0)
    cv.add('#7a5aff', np.exp(-((L - 0.52) / 0.11) ** 2) * cl ** 6 * tex * 0.6)
    cv.add('#ff4ad0', np.exp(-((L - 0.25) / 0.05) ** 2) * cl ** 8 * tex * (1 - hole) * 0.85)
    segs = []
    for Lv in (0.15, 0.25, 0.36, 0.52, 0.72, 1.0):
        for sg in (-1, 1):
            segs.append([(ex + sg * Lv * math.cos(t) ** 3, ey - Lv * math.cos(t) ** 2 * math.sin(t)) for t in np.linspace(-1.35, 1.35, 60)])
    cv.add('#a8c8ff', lines(segs, 0.003, soft=1.2) * (1 - ell(ex, ey, er)) * 0.35)
    K.planet(cv, ex, ey, er, 'earth')
    for py in (ey - er, ey + er):
        cv.add('#5aff9a', ell(ex, py, 0.04, 0.012, soft=4.0) * 0.6)
    cv.glow(ring(hx, hy, hr, hr, 0.006), '#ff9af0', 0.02, 0.8)
    cv.add('#7fe0ff', ell(hx, hy, hr, soft=2.0) * 0.12)
    cv.add('#e0f8ff', ring(hx, hy, hr, hr, 0.004) * 0.8)
    K.ring_station(cv, hx, hy, s=0.085, tilt=-12)
    return fin(cv, 'silver', 'silver')


ICONS['fb10_van_allen_sanctuary'] = fb10_van_allen_sanctuary


def fb10_kessler_reclamation():
    cv = Canvas(4206)
    K.space(cv, '#05090f', neb='#10283a', nstars=55)
    globe(cv, 0.1, 2.0, 1.22, '#1f5fae', land='#5f8a4c', atmo='#8fc8ff', light=(0.3, -0.9), scale=2.2)
    rng = cv.rng
    shards = []
    for i in range(70):
        x = XMIN + (XMAX - XMIN) * rng.random()
        y = 0.04 + 0.7 * rng.random()
        if math.hypot(x - 0.5, y - 0.42) > 0.27:
            shards.append(shard_pts(rng, x, y, 0.006 + 0.012 * rng.random() * (1.0 if x > 0.5 else 0.5)))
    cv.shape(polys(shards), '#9a8f86', bevel=0.003, shadow=0, outline=0.4, ow=0.004, gloss=0.6)
    sx, sy, sr = 0.5, 0.42, 0.21
    plates = np.floor(noise(rng, 7, 1) * 6) / 6.0
    col = full3('#8f969e') * (0.8 + 0.4 * plates[..., None]) * (0.92 + 0.16 * noise(rng, 60, 2)[..., None])
    disc = sphere_col(cv, sx, sy, sr, col, light=(-0.55, -0.6), amb=0.2)
    eb = ring(sx, sy + 0.02, sr * 0.995, sr * 0.22, 0.022) * band(sy + 0.02, 2) * disc
    cv.flat(eb, '#c9a24a', 0.85)
    cv.mul(lines([[(sx + sr * u, sy + 0.02 + sr * 0.22 * math.sqrt(1 - u * u) - 0.006), (sx + sr * u, sy + 0.02 + sr * 0.22 * math.sqrt(1 - u * u) + 0.006)]
                  for u in np.linspace(-0.9, 0.9, 30)], 0.003) * eb, 0.55)
    cv.add('#ffffff', ell(sx - sr * 0.45, sy - sr * 0.5, sr * 0.22, sr * 0.14, soft=6.0) * 0.4)
    for (tx, ty, a, fx) in ((0.16, 0.25, 15, 1), (0.88, 0.62, 200, -1), (0.86, 0.17, 160, -1), (0.2, 0.68, -20, 1)):
        nx, ny = tx + 0.09 * math.cos(math.radians(a)), ty + 0.09 * math.sin(math.radians(a))
        cv.shape(lines([[(nx, ny), rp([(nx + 0.04, ny + d)], a, nx, ny)[0]] for d in (-0.02, 0.02)], 0.006), '#e0a030', bevel=0.002, shadow=0, outline=0.4, ow=0.004)
        cv.shape(poly(shard_pts(rng, *rp([(nx + 0.05, ny)], a, nx, ny)[0], 0.022)), '#7a6a60', bevel=0.006, gloss=0.5)
        craft(cv, tx, ty, 0.17, a=a, trim='#e0a030', flame='#ffb04a')
    return fin(cv, 'gold', 'gold')


ICONS['fb10_kessler_reclamation'] = fb10_kessler_reclamation


def fb10_shipwrights_crown():
    cv = Canvas(4207)
    K.space(cv, '#0a0820', neb='#2c1a5c', nstars=70)
    K.planet(cv, 1.1, 0.30, 0.12, 'moon')
    cx, cy, rx, ry = 0.5, 0.70, 0.40, 0.10
    sx, sy = 0.84, 0.17                                    # a finished hull lights its drive downrange
    cv.add('#bfe8ff', np.clip(1 - np.hypot(XN - sx + 0.05, YN - sy) / 0.12, 0, 1) ** 2 * 0.9)
    cv.shape(rot(rrect(sx, sy - 0.012, sx + 0.1, sy + 0.012, 0.01), 12, sx, sy), K.HULL, bevel=0.006, gloss=0.6)
    cv.shape(rot(ell(sx, sy, 0.006, 0.03), 12, sx, sy), '#8a6a3a', bevel=0.004, shadow=0)

    def cradle(a, hull=True):
        x, y = cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))
        sc = 0.75 + 0.3 * (math.sin(math.radians(a)) + 1) / 2
        h, w = 0.30 * sc, 0.038 * sc
        if hull:
            cv.shape(union(rrect(x - w * 0.55, y - h * 0.86, x + w * 0.55, y - 0.03, w * 0.4), ell(x, y - h * 0.86, w * 0.55, w * 1.2)),
                     '#eef2f8', bevel=w * 0.35, gloss=0.6, shadow=0.15)
            cv.shape(ell(x, y - 0.03, w * 1.1, w * 0.35), '#7a5a3a', bevel=0.004, shadow=0)
        segs = [[(x - w, y), (x - w, y - h)], [(x + w, y), (x + w, y - h)]] + [[(x - w, y - h * k), (x + w, y - h * k)] for k in (0.25, 0.5, 0.75)]
        cv.shape(lines(segs, 0.006), '#e9c45a', bevel=0.002, shadow=0.15, outline=0.45, ow=0.004, gloss=0.7)
        cv.shape(poly([(x - w * 1.3, y - h), (x, y - h - w * 2.4), (x + w * 1.3, y - h)]), '#f1cc5a', bevel=w * 0.4, gloss=0.8)
        lamps(cv, [(x, y - h - w * 2.5)], '#fff2c0', 0.005)

    angs = sorted(range(0, 360, 30), key=lambda a: math.sin(math.radians(a)))
    for a in [a for a in angs if math.sin(math.radians(a)) <= 0]:
        cradle(a, hull=a not in (210,))
    cv.shape(truss(cx, cy + 0.02, cx, cy - 0.30, 0.04, 6), K.STEEL, bevel=0.002, shadow=0.15, outline=0.4, ow=0.005)
    cv.shape(ring(cx, cy, rx, ry, 0.03), hgrad('#fff0b0', '#b07a1c', cx - rx, cx + rx), bevel=0.01, gloss=0.7)
    cv.shape(lines([[(cx, cy), p] for p in epts(cx, cy, rx, ry, 15, 165, 4)], 0.006), K.STEEL, bevel=0.002, shadow=0, outline=0.4, ow=0.004)
    for a in [a for a in angs if math.sin(math.radians(a)) > 0]:
        cradle(a, hull=a not in (60,))
    return fin(cv, 'gold', 'gold')


ICONS['fb10_shipwrights_crown'] = fb10_shipwrights_crown


def fb10_interplanetary_clearing_house():
    cv = Canvas(4208)
    K.space(cv, '#08140f', neb='#1c4a38', neb2='#4a3a14', nstars=70)
    px, py = 0.5, 0.30                                     # the pivot: the Sun's own clock
    for rr_, n, c, off in ((0.27, 24, '#f1cc5a', 0), (0.20, 24, '#5ad8c0', 7.5)):
        tk = [[(px + rr_ * math.cos(math.radians(a + off)), py + rr_ * math.sin(math.radians(a + off))),
               (px + (rr_ - 0.025) * math.cos(math.radians(a + off)), py + (rr_ - 0.025) * math.sin(math.radians(a + off)))] for a in range(0, 360, 360 // n)]
        cv.add(c, np.clip(blur(lines(tk, 0.005), 0.006) * 1.5, 0, 1) * 0.5 + lines(tk, 0.004) * 0.6)
        cv.add(c, ring(px, py, rr_ + 0.006, rr_ + 0.006, 0.003) * 0.4)
    cv.shape(line([(px, py), (px + 0.2 * math.cos(math.radians(-60)), py + 0.2 * math.sin(math.radians(-60)))], 0.008), '#f1cc5a', bevel=0.003, shadow=0, gloss=0.8)
    cv.shape(line([(px, py), (px + 0.15 * math.cos(math.radians(-100)), py + 0.15 * math.sin(math.radians(-100)))], 0.008), '#5ad8c0', bevel=0.003, shadow=0, gloss=0.8)
    tilt = -6
    bl, br = rp([(px - 0.36, py + 0.06), (px + 0.36, py + 0.06)], tilt, px, py)
    cv.shape(poly([(px - 0.02, py), (px + 0.02, py), (px + 0.035, 0.84), (px - 0.035, 0.84)]), '#d9b04a', bevel=0.015, gloss=0.6)
    cv.shape(rect(px - 0.17, 0.84, px + 0.17, 0.88), K.MARBLE, bevel=0.01)
    cv.shape(rect(px - 0.24, 0.88, px + 0.24, 0.93), darken(K.MARBLE, 0.1), bevel=0.01)
    cv.shape(line([bl, br], 0.022), hgrad('#fff0b0', '#b07a1c', bl[0], br[0]), bevel=0.008, gloss=0.8)
    for (bx, by), body, pr in ((bl, 'rock', 0.075), (br, 'titan', 0.085)):
        pany = by + 0.30
        cv.shape(lines([[(bx, by), (bx - 0.11, pany)], [(bx, by), (bx + 0.11, pany)]], 0.005), '#b07a1c', bevel=0.002, shadow=0, outline=0.3, ow=0.004)
        K.planet(cv, bx, pany - pr * 0.75, pr, body)
        cv.shape(ell(bx, pany, 0.13, 0.05) * band(pany - 0.01, 2), '#f1cc5a', bevel=0.012, gloss=0.7)
        cv.shape(ell(bx, by, 0.018), '#f1cc5a', bevel=0.01, gloss=0.8, shadow=0)
    sig = epts(px, py + 0.42, 0.40, 0.40, 200, 340, 50)
    cv.add('#bfffe8', dotm(sig[::2], 0.004) * 0.7)
    lamps(cv, [sig[30]], '#dfffef', 0.01, 0.03)
    K.planet(cv, px, py, 0.05, 'sun')
    if WIDE:
        X.freighter(cv, -0.1, 0.55, 0.28, ang=-12)
        X.freighter(cv, 1.12, 0.62, 0.26, ang=200, trim='#5ad8c0')
    return fin(cv, 'gold', 'gold')


ICONS['fb10_interplanetary_clearing_house'] = fb10_interplanetary_clearing_house


def fb6_martian_ecopoiesis_bureau():
    cv = Canvas(4209)
    hz = 0.56
    K.sky(cv, 'mars', horizon=hz, clouds=0.3)
    cv.over('#4a7ab8', np.clip(1 - YN / 0.45, 0, 1) * 0.6)                                # the air is thickening: blue overhead
    K.planet(cv, 0.86, 0.13, 0.024, 'rock')
    K.hills(cv, hz - 0.01, '#a65a3a', amp=0.025, seed_scale=5)
    for x in ([0.06, 0.16] + ([-0.16, -0.06] if WIDE else [])):                             # perfluorocarbon works on the horizon
        K.puff(cv, x + 0.01, hz - 0.12, 0.05, n=5, col='#f6e6f0', drift=(0.035, -0.03), a=0.7)
        cv.shape(rect(x - 0.012, hz - 0.11, x + 0.012, hz + 0.005), '#6a5a5a', bevel=0.004, shadow=0)
    K.land(cv, '#b5532c', hz, haze_col='#e6b07a', haze=0.4)
    ts = np.linspace(0, 1, 40)
    cxs = [0.46 + 0.16 * math.sin(t * 4.0) * t for t in ts]
    ys = [hz + 0.005 + (1.06 - hz) * t ** 1.4 for t in ts]
    def chan(k):
        w = [0.008 + 0.2 * t * k for t in ts]
        return poly([(x - ww, y) for x, ww, y in zip(cxs, w, ys)] + [(x + ww, y) for x, ww, y in zip(cxs[::-1], w[::-1], ys[::-1])])
    grass = chan(1.0)
    cv.over(full3('#5f9a3c') * (0.7 + 0.5 * noise(cv.rng, 40, 2)[..., None]), grass)
    cv.mul(sub(chan(1.06), grass) * 1.0, 0.2)
    cv.shape(chan(0.32), vgrad('#9fd0e8', '#2f6f9a', hz, 1.0), bevel=0.006, shadow=0, outline=0.3, gloss=0.6)
    tufts = [[(x, y), (x + 0.006 * (cv.rng.random() - 0.5), y - 0.025 * t)] for _ in range(160)
             for t in [cv.rng.random()] for x, y in [(cxs[int(t * 39)] + (cv.rng.random() - 0.5) * 0.38 * t, ys[int(t * 39)])]]
    cv.add('#a8e070', lines(tufts, 0.003) * grass * 0.6)
    bx, by = 0.80, 0.80                                        # the Bureau and its great pressure gauge
    cv.shape(poly([(bx - 0.2, by), (bx - 0.16, by - 0.16), (bx + 0.28, by - 0.16), (bx + 0.3, by)]), '#d8d0c4', bevel=0.014)
    cv.shape(rect(bx - 0.16, by - 0.12, bx + 0.28, by - 0.08), '#5aa0c8', bevel=0.006, shadow=0, gloss=0.7)
    gx, gy, gr = bx + 0.02, by - 0.18, 0.13
    cv.shape(ell(gx, gy, gr) * band(-1, gy + 0.02), '#2a3040', bevel=0.02, gloss=0.4)
    cv.shape(arc(gx, gy, gr * 0.78, gr * 0.78, 180, 290, 0.022), '#c84a2a', bevel=0.004, shadow=0, outline=0.2)
    cv.shape(arc(gx, gy, gr * 0.78, gr * 0.78, 290, 360, 0.022), '#5fc04a', bevel=0.004, shadow=0, outline=0.2)
    cv.shape(line([(gx, gy), (gx + gr * 0.7 * math.cos(math.radians(305)), gy + gr * 0.7 * math.sin(math.radians(305)))], 0.009), '#fff2c0', bevel=0.003, shadow=0, gloss=0.8)
    cv.shape(ell(gx, gy, 0.016), '#f1cc5a', bevel=0.008, shadow=0, gloss=0.8)
    cv.shape(rect(gx - gr - 0.01, gy + 0.005, gx + gr + 0.01, gy + 0.025), K.STEEL, bevel=0.006)
    return fin(cv, 'silver', 'silver')


ICONS['fb6_martian_ecopoiesis_bureau'] = fb6_martian_ecopoiesis_bureau


def fb6_lunar_mass_driver_grid():
    cv = Canvas(4210)
    hz = 0.52
    K.surface(cv, 'moon', horizon=hz)
    K.planet(cv, 0.84, 0.15, 0.075, 'earth')
    vx, vy = 0.44, hz
    segs, coils = [], []
    for i in range(-7, 8):
        fx = vx + i * 0.21
        for o in (-0.035, 0.035):
            segs.append([(fx + o, 1.05), (vx + i * 0.004, vy + 0.004)])
        for k in range(1, 26):
            t = 1 - 1 / (1 + 0.28 * k)
            y = 1.05 + (vy + 0.004 - 1.05) * t
            x = fx + (vx + i * 0.004 - fx) * t
            ww = 0.06 * (1 - t) + 0.001
            coils.append([(x - ww, y), (x + ww, y)])
    cv.shape(lines(coils, 0.006), '#6f7a88', bevel=0.002, shadow=0.15, outline=0.35, ow=0.004)
    cv.add('#7fe0ff', lines(coils, 0.002) * 0.4)
    cv.shape(lines(segs, 0.007), K.STEEL, bevel=0.002, shadow=0.1, outline=0.35, ow=0.004, gloss=0.7)
    for i, t0 in ((-1, 0.55), (0, 0.25), (1, 0.7), (-3, 0.4), (2, 0.15)):   # canisters racing up the tracks
        fx = vx + i * 0.21
        p = lambda t: (fx + (vx + i * 0.004 - fx) * t, 1.05 + (vy + 0.004 - 1.05) * t)
        sm = line([p(t0), p(t0 + 0.12)], 0.02 * (1 - t0) + 0.004, soft=1.5)
        cv.glow(sm, '#7fe0ff', 0.03, 0.9)
        cv.add('#e8fbff', sm)
    trails = [epts(vx + 0.9, vy, 0.9, 0.55 + 0.1 * j, 180, 205 + 6 * j, 30) for j in range(4)]   # thrown off the limb
    for j, tr in enumerate(trails):
        cv.add('#9fe8ff', dotm(tr[::2], 0.003) * 0.6)
        lamps(cv, [tr[-1]], '#e8fbff', 0.006, 0.02)
    cv.glow(ell(vx, vy, 0.03, 0.012), '#9fe8ff', 0.04, 0.9)
    return fin(cv, 'silver', 'silver')


ICONS['fb6_lunar_mass_driver_grid'] = fb6_lunar_mass_driver_grid


def clouddeck(cv, horizon, top, bottom, n=5, wob=0.07):
    """Layered soft cloud deck from the horizon down (for gas-giant / Venus scenes)."""
    for i in range(n):
        yb = horizon + i * (1 - horizon) / float(n)
        prof = yb + (noise(cv.rng, 3 + i, 2)[0, :] - 0.5) * wob
        m = P.ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 2.5)
        cv.over(mix(bottom, top, 0.15 + i * 0.16), m * 0.9)


def fb6_venusian_aerostat_capitol():
    cv = Canvas(4211)
    K.sky(cv, 'venus', clouds=0.45, horizon=0.7)
    cv.add('#fff6d0', np.clip(1 - np.hypot(XN - 1.0, YN - 0.12) / 0.6, 0, 1) ** 2 * 0.6)  # permanent afternoon
    clouddeck(cv, 0.68, '#c8952c', '#fff0c0')
    if WIDE:
        K.aerostat(cv, -0.1, 0.36, 0.16)
        K.aerostat(cv, 1.12, 0.52, 0.13)
    cx, cy, rx, ry = 0.5, 0.36, 0.40, 0.12
    angs = sorted(range(0, 360, 36), key=lambda a: math.sin(math.radians(a + 18)))
    def env(a):
        x, y = cx + rx * math.cos(math.radians(a + 18)), cy + ry * math.sin(math.radians(a + 18))
        sc = 0.8 + 0.25 * (math.sin(math.radians(a + 18)) + 1) / 2
        cv.shape(lines([[(x, y + 0.03 * sc), (x, y + 0.1 * sc)]], 0.004), K.SLATE, bevel=0, shadow=0, outline=0.3, ow=0.003)
        cv.shape(rrect(x - 0.022 * sc, y + 0.09 * sc, x + 0.022 * sc, y + 0.125 * sc, 0.008), K.STEEL, bevel=0.006, gloss=0.4)
        cv.add('#ffe9a0', rect(x - 0.014 * sc, y + 0.1 * sc, x + 0.014 * sc, y + 0.108 * sc) * 0.8)
        cv.shape(ell(x, y, 0.085 * sc, 0.05 * sc), vgrad('#fffaf0', '#d8c8a8', y - 0.05, y + 0.05), bevel=0.03 * sc, depth=1.5, gloss=0.5)
    for a in [a for a in angs if math.sin(math.radians(a + 18)) <= 0]:
        env(a)
    cv.shape(ring(cx, cy, rx, ry, 0.008) * band(-1, cy), K.STEEL, bevel=0.003, shadow=0, outline=0.3)
    hy = 0.62
    cv.shape(lines([[p, (cx, hy - 0.16)] for p in epts(cx, cy, rx, ry, 0, 360, 10)], 0.004), K.SLATE, bevel=0, shadow=0, outline=0.3, ow=0.003)
    cv.shape(poly([(cx - 0.15, hy - 0.06), (cx + 0.15, hy - 0.06), (cx + 0.08, hy + 0.06), (cx - 0.08, hy + 0.06)]), K.HULL, bevel=0.015, gloss=0.5)
    cv.shape(rect(cx - 0.13, hy - 0.06, cx + 0.13, hy - 0.025), '#ffd98a', bevel=0.004, shadow=0, outline=0.3, gloss=0.6)
    K.columns(cv, cx - 0.13, cx + 0.13, hy - 0.06, hy - 0.025, 8, K.MARBLE)
    cv.shape(rect(cx - 0.15, hy - 0.08, cx + 0.15, hy - 0.06), K.MARBLE, bevel=0.006)
    K.dome(cv, cx, hy - 0.078, 0.11, 0.08, '#e9c45a', finial=None, ribs=5)
    cv.shape(ring(cx, cy, rx, ry, 0.008) * band(cy, 2), K.STEEL, bevel=0.003, shadow=0, outline=0.3)
    for a in [a for a in angs if math.sin(math.radians(a + 18)) > 0]:
        env(a)
    return fin(cv, 'silver', 'silver')


ICONS['fb6_venusian_aerostat_capitol'] = fb6_venusian_aerostat_capitol


def sol_reserve_exchange():
    cv = Canvas(4212)
    K.sky(cv, 'dawn', clouds=0.3, horizon=0.84)
    cells = epts(0.5, 1.9, 1.75, 1.75, 243, 297, 24)          # the vault: a capacitor farm in orbit
    cv.add('#9fe8ff', line(cells, 0.004, soft=1.5) * 0.5)
    for (x, y) in cells:
        cv.glow(ell(x, y, 0.012, 0.022), '#7fd8ff', 0.02, 0.6)
        cv.shape(rrect(x - 0.011, y - 0.022, x + 0.011, y + 0.022, 0.008), '#dff4ff', bevel=0.006, gloss=0.8, shadow=0, outline=0.4, ow=0.004)
    if WIDE:
        for x in (-0.1, 0.03, 0.97, 1.1):
            b, h = 0.86, 0.36 + 0.06 * (abs(x - 0.5) < 0.6)
            cv.shape(rrect(x - 0.022, b - h, x + 0.022, b, 0.01), '#d8dde6', bevel=0.012, gloss=0.5)
            for k in range(7):
                cv.shape(ell(x, b - h * (0.18 + 0.11 * k), 0.04, 0.01), '#e9c45a', bevel=0.005, shadow=0.1, gloss=0.6)
            cv.glow(ell(x, b - h - 0.01, 0.045, 0.016), '#9fe8ff', 0.03, 0.8)
            cv.shape(ring(x, b - h - 0.01, 0.045, 0.016, 0.01), '#e8fbff', bevel=0.004, shadow=0, gloss=0.8)
            tx, ty = min(cells, key=lambda p: abs(p[0] - x))
            bolt = [(x + (tx - x) * t + (cv.rng.random() - 0.5) * 0.03 * (0 < t < 1), b - h - 0.02 + (ty + 0.03 - b + h + 0.02) * t) for t in np.linspace(0, 1, 7)]
            X.beam(cv, *bolt[0], *bolt[1], '#bfefff', w=0.002, strength=0.6)
            for p, q in zip(bolt[1:-1], bolt[2:]):
                X.beam(cv, p[0], p[1], q[0], q[1], '#bfefff', w=0.002, strength=0.6)
    K.land(cv, '#8a8a92', 0.84, rough=0.15)
    X.beam(cv, 0.5, 0.15, 0.5, 0.34, '#9fe8ff', w=0.012)
    cv.glow(ell(0.5, 0.15, 0.03), '#9fe8ff', 0.05, 0.9)
    K.temple(cv, 0.5, 0.88, w=0.62, h=0.50, n=6, col=K.MARBLE, tym='#c9a24a')
    cv.glow(ell(0.5, 0.35, 0.03), '#9fe8ff', 0.06, 0.9)
    cv.shape(ell(0.5, 0.35, 0.03), rgrad(0.49, 0.34, 0.03, '#ffffff', '#6fd0ff'), bevel=0.015, gloss=0.9)
    cv.shape(ring(0.5, 0.35, 0.05, 0.05, 0.008), '#f1cc5a', bevel=0.004, shadow=0.15, gloss=0.8)
    return fin(cv, 'silver', 'silver')


ICONS['sol_reserve_exchange'] = sol_reserve_exchange


def sol_assembly():
    cv = Canvas(4213)
    K.sky(cv, 'dusk', clouds=0.25, horizon=0.8, ground='#3f4a3a', haze=0.3)
    ecl = epts(0.5, 1.6, 1.5, 1.5, 228, 312, 60)                # a conjunction sets the calendar
    cv.add('#ffe0c0', dotm(ecl[::2], 0.0025) * 0.5)
    for a, body, r in ((263, 'mars', 0.016), (269, 'venus', 0.022), (276, 'jupiter', 0.032), (284, 'saturn', 0.02)):
        x, y = 0.5 + 1.5 * math.cos(math.radians(a)), 1.6 + 1.5 * math.sin(math.radians(a))
        cv.add('#fff0d0', np.clip(1 - np.hypot(XN - x, YN - y) / (r * 3.5), 0, 1) ** 2 * 0.6)
        K.planet(cv, x, y, r, body, ring=True)
    if WIDE:
        K.skyline(cv, base=0.8, x0=XMIN, x1=XMAX, n=18, hmin=0.04, hmax=0.12, col='#2e3050', night=True)
    X.beam(cv, 0.5, 0.36, 0.5, -0.05, '#ffe9b0', w=0.006, strength=0.5)
    cv.shape(rect(0.13, 0.80, 0.87, 0.84), darken(K.MARBLE, 0.08), bevel=0.008)
    cv.shape(rect(0.09, 0.84, 0.91, 0.88), darken(K.MARBLE, 0.16), bevel=0.008)
    cv.shape(rect(0.2, 0.62, 0.8, 0.80), '#3a2a2a', bevel=0.01)
    cv.add('#ffcf7a', rect(0.2, 0.64, 0.8, 0.80) * 0.35)
    K.columns(cv, 0.2, 0.8, 0.625, 0.80, 11, K.MARBLE)
    cv.shape(rect(0.18, 0.585, 0.82, 0.628), K.MARBLE, bevel=0.01)
    dm = ell(0.5, 0.59, 0.27, 0.19) * band(-1, 0.59)
    cv.shape(dm, vgrad('#bfe8f0', '#3f8a9a', 0.40, 0.59), bevel=0.04, depth=1.4, gloss=0.6)
    cv.mul(union(*[arc(0.5, 0.59, 0.27 * t, 0.19, 180, 360, 0.005) for t in (0.33, 0.66)]) * dm, 0.3)
    cv.shape(rect(0.47, 0.37, 0.53, 0.41), K.MARBLE, bevel=0.008)
    cv.shape(ell(0.5, 0.37, 0.035, 0.012), '#f1cc5a', bevel=0.006, gloss=0.8, shadow=0)
    cols = ['#2f7fd0', '#c8643a', '#e8c877', '#d9b48a', '#e0942c', '#9fe6ea', '#7a5aff', '#c0c0c0']
    xs = [0.06, 0.13, 0.87, 0.94] + ([-0.2, -0.13, -0.06, 1.06, 1.13, 1.2] if WIDE else [])
    for i, x in enumerate(xs):
        cv.shape(line([(x, 0.9), (x, 0.58)], 0.006), K.STEEL, bevel=0.002, shadow=0.15, outline=0.4, ow=0.004)
        cv.shape(poly([(x + 0.004, 0.6), (x + 0.05, 0.6), (x + 0.05, 0.72), (x + 0.027, 0.70), (x + 0.004, 0.72)]), cols[i % len(cols)], bevel=0.008, gloss=0.3)
    return fin(cv, 'silver', 'silver')


ICONS['sol_assembly'] = sol_assembly


def fb6_titan_cryochemical_conservatory():
    cv = Canvas(4214)
    hz = 0.64
    K.sky(cv, 'titan', clouds=0.3, horizon=hz)
    K.planet(cv, 0.82, 0.18, 0.075, 'saturn')
    cv.over('#e0902c', band(-1, hz) * 0.5)                                      # the haze veils Saturn
    rain = [[(x, y), (x - 0.012, y + 0.05)] for x, y in zip(XMIN + (XMAX - XMIN) * cv.rng.random(140), cv.rng.random(140) * 0.9)]
    cv.add('#ffd8a0', lines(rain, 0.002, soft=1.2) * 0.3)
    K.hills(cv, hz - 0.02, '#7a4a1c', amp=0.03, seed_scale=4)
    K.land(cv, '#5a3a1c', hz, rough=0.4)
    prof = 0.9 + (noise(cv.rng, 4, 2)[0, :] - 0.5) * 0.05                      # an ethane shore in the foreground
    lake = P.ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 1.0)
    cv.over(vgrad('#3a2410', '#120a06', 0.88, 1.0), lake)
    cv.add('#ffb050', lake * np.clip((noise(cv.rng, 50, 2) - 0.6) * 4, 0, 1) * 0.35)
    W = union(rect(0.12, 0.63, 0.88, 0.80), ell(0.5, 0.635, 0.38, 0.05) * band(-1, 0.635))
    D = union(rect(0.36, 0.50, 0.64, 0.80), ell(0.5, 0.50, 0.14, 0.17) * band(-1, 0.50))
    G = union(W, D)
    cv.glow(G, '#7fe0ff', 0.05, 0.45)
    cv.flat(G, '#14262e', 0.92)
    K.crystal(cv, 0.5, 0.79, 0.2, '#7fe0ff', n=3)
    for x, liq, s in ((0.2, '#5aff9a', 0.12), (0.29, '#ff6ad0', 0.09), (0.71, '#ffd84a', 0.1), (0.8, '#5ad8ff', 0.13)):
        cv.glow(ell(x, 0.78 - s * 0.2, s * 0.25), liq, 0.03, 0.6)
        X.flask(cv, x, 0.79, s, liquid=liq)
    ribs = lines([[(x, 0.5), (x, 0.8)] for x in np.arange(0.14, 0.88, 0.045)] + [[(0.12, 0.715), (0.88, 0.715)]], 0.004)
    ribs = union(ribs, *[arc(0.5, 0.50, 0.14 * t, 0.17, 180, 360, 0.004) for t in (0.35, 0.7, 1.0)])
    cv.add('#bfefff', G * vgrad('#bfefff', '#000000', 0.3, 0.8)[..., 0] * 0.25)
    cv.shape(ribs * G, '#d8dde6', bevel=0.002, shadow=0, outline=0.35, ow=0.003)
    cv.shape(rect(0.09, 0.79, 0.91, 0.83), K.SLATE, bevel=0.008)
    for x in (0.1, 0.9):
        K.puff(cv, x, 0.82, 0.05, n=4, col='#fff4e8', drift=(0.03 * (1 if x > 0.5 else -1), -0.012), a=0.55)
    return fin(cv, 'silver', 'silver')


ICONS['fb6_titan_cryochemical_conservatory'] = fb6_titan_cryochemical_conservatory


def fb6_belt_logistics_directorate():
    cv = Canvas(4215)
    K.space(cv, '#0a0812', neb='#2a1c3a', nstars=60)
    cv.add('#ffb050', np.clip(1 - np.hypot(XN + 0.4, YN - 1.2) / 1.1, 0, 1) ** 2 * 0.35)
    sx, sy = -0.9, 1.5
    orbs = {R: epts(sx, sy, R, R, 282, 352, 90) for R in (1.45, 1.62, 1.8, 2.0, 2.2)}
    cv.add('#6a7ac0', lines(list(orbs.values()), 0.003, soft=1.2) * 0.4)
    rng = cv.rng
    rocks, depots = [], []
    for R, pts in orbs.items():
        for p in pts[int(rng.integers(0, 6))::9]:
            rocks.append(shard_pts(rng, p[0], p[1], 0.008 + 0.01 * rng.random()))
    cv.shape(polys(rocks), '#8a7c70', bevel=0.004, shadow=0, outline=0.4, ow=0.004, gloss=0.4)
    def bez(a, b, h):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - h
        return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * mx + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * my + t * t * b[1]) for t in np.linspace(0, 1, 40)]
    xfers = [bez(orbs[1.45][10], orbs[1.8][40], 0.1), bez(orbs[2.0][30], orbs[1.62][75], 0.12), bez(orbs[2.2][8], orbs[2.0][62], 0.08),
             bez(orbs[1.62][20], orbs[2.2][55], 0.14)]
    for tr in xfers:
        cv.add('#ffd27a', dotm(tr[::2], 0.0035) * 0.85)
        lamps(cv, [tr[0], tr[-1]], '#7fe0ff', 0.007)
    craft(cv, *xfers[0][24], 0.1, a=-30, trim='#ffd27a', flame='#ffb04a')
    craft(cv, *xfers[1][14], 0.1, a=160, trim='#7fe0ff', flame='#ffb04a')
    ax, ay, ar = 0.5, 0.52, 0.2                              # the Directorate: a hollowed rock
    pts = [(ax + ar * (1 + 0.16 * math.sin(3 * t + 1) + 0.08 * math.cos(5 * t)) * math.cos(t),
            ay + ar * 0.8 * (1 + 0.12 * math.cos(4 * t)) * math.sin(t)) for t in np.linspace(0, 6.283, 60)]
    am = poly(pts, soft=1.0)
    col = full3('#7a6a5a') * (0.7 + 0.6 * noise(rng, 18, 3)[..., None])
    cv.shape(am, col, bevel=0.07, depth=1.4, gloss=0.15)
    for (x, y, r) in ((0.38, 0.42, 0.03), (0.6, 0.64, 0.025), (0.42, 0.66, 0.02)):
        cv.shape(ell(x, y, r, r * 0.7), '#5a4a3c', bevel=0.01, depth=-1, shadow=0, outline=0.2, gloss=0)
    cv.shape(ell(0.56, 0.5, 0.075, 0.06), '#120c10', bevel=0.012, depth=-1.2, shadow=0, gloss=0)
    for k, t in enumerate((1.0, 0.72, 0.5, 0.32)):
        cv.add('#ffd27a', ring(0.56 + 0.012 * (1 - t), 0.5, 0.068 * t, 0.054 * t, 0.003) * (0.9 - 0.15 * k))
    lamps(cv, [(0.3 + 0.03 * i, 0.55 + 0.012 * i) for i in range(5)], '#ffe9a0', 0.005)
    X.dish(cv, 0.40, 0.37, 0.16, ang=-25)
    K.mast(cv, 0.62, 0.38, 0.14)
    return fin(cv, 'silver', 'silver')


ICONS['fb6_belt_logistics_directorate'] = fb6_belt_logistics_directorate


def fb10_heliopause_beacon():
    cv = Canvas(4216)
    K.space(cv, '#05040f', neb='#1a0a2a', nstars=90)
    sx, sy, R = (-0.15, 0.62, 0.86) if WIDE else (0.06, 0.66, 0.66)
    d = np.hypot(XN - sx, YN - sy)
    tex = noise(cv.rng, 10, 4)
    cv.over('#0c1638', np.clip((d - R) / 0.03, 0, 1) * 0.5)                         # interstellar space beyond the wall
    cv.add('#7a3ac0', np.clip((d - (R - 0.24)) / 0.24, 0, 1) * (d < R) * tex * 0.55)  # the heliosheath
    cv.add('#ff9a6a', np.exp(-((d - (R - 0.24)) / 0.005) ** 2) * 0.3)               # termination shock
    cv.add('#3ad8c0', np.exp(-((d - R) / 0.022) ** 2) * (0.5 + 0.8 * tex) * 0.85)     # the heliopause
    flare(cv, sx, sy, 0.018, '#fff0c8')
    by = 0.40
    bx = sx + math.sqrt(R * R - (by - sy) ** 2)
    waves = [epts(bx, by, r, r, 160, 210, 30) for r in (0.12, 0.2, 0.28, 0.36, 0.44)]
    for i, w in enumerate(waves):
        cv.add('#9ff8ff', np.clip(blur(line(w, 0.004), 0.006) * 2, 0, 1) * (0.55 - 0.09 * i))
    u, v = (0.11, -0.13), (0.15, 0.06)                      # phased array: a lattice plane
    P0 = (bx - u[0] - v[0] * 0.2, by - u[1] - v[1] * 0.2)
    corner = lambda a, b: (P0[0] + u[0] * a + v[0] * b, P0[1] + u[1] * a + v[1] * b)
    cv.shape(poly([corner(0, -1), corner(2, -1), corner(2, 1.4), corner(0, 1.4)]), '#2a2a44', bevel=0.01, gloss=0.3)
    segs = [[corner(a, -1), corner(a, 1.4)] for a in np.linspace(0, 2, 7)] + [[corner(0, b), corner(2, b)] for b in np.linspace(-1, 1.4, 8)]
    cv.shape(lines(segs, 0.004), '#c9b8e8', bevel=0.002, shadow=0, outline=0.3, ow=0.003, gloss=0.6)
    lamps(cv, [corner(a, b) for a in np.linspace(0, 2, 7) for b in np.linspace(-1, 1.4, 8)], '#9ff8ff', 0.004, 0.012)
    cx_, cy_ = corner(1, 0.2)
    cv.shape(truss(cx_, cy_, cx_ + 0.02, cy_ + 0.2, 0.03, 5), K.STEEL, bevel=0.002, shadow=0.15, outline=0.4, ow=0.004)
    cv.shape(ell(cx_ + 0.02, cy_ + 0.21, 0.03, 0.02), K.HULL, bevel=0.012, gloss=0.6)
    cv.glow(ell(cx_ + 0.02, cy_ + 0.21, 0.015), '#3ad8c0', 0.04, 0.9)
    return fin(cv, 'gold', 'gold')


ICONS['fb10_heliopause_beacon'] = fb10_heliopause_beacon


def emblem(kind, x, y, s):
    """White heraldic emblem mask for a habitat-nation: ring, dome, aerostat, rock, crescent, cylinder."""
    if kind == 'ring':
        return union(ring(x, y, s, s * 0.45, s * 0.25), ell(x, y, s * 0.2, s * 0.12))
    if kind == 'dome':
        return union(ell(x, y + s * 0.3, s, s * 0.9) * band(-1, y + s * 0.3), rect(x - s * 1.1, y + s * 0.3, x + s * 1.1, y + s * 0.45))
    if kind == 'aerostat':
        return union(ell(x, y - s * 0.2, s, s * 0.45), poly([(x - s * 0.4, y + s * 0.2), (x + s * 0.4, y + s * 0.2), (x + s * 0.2, y + s * 0.55), (x - s * 0.2, y + s * 0.55)]))
    if kind == 'rock':
        return poly([(x - s, y), (x - s * 0.5, y - s * 0.8), (x + s * 0.4, y - s * 0.7), (x + s, y + s * 0.1), (x + s * 0.3, y + s * 0.8), (x - s * 0.6, y + s * 0.6)])
    if kind == 'crescent':
        return sub(ell(x, y, s * 0.9), ell(x + s * 0.4, y - s * 0.2, s * 0.75))
    return rot(rrect(x - s, y - s * 0.35, x + s, y + s * 0.35, s * 0.3), -30, x, y)


def fb10_sol_born_registry():
    cv = Canvas(4217)
    K.interior(cv, '#15142a', '#3a3462', cx=0.5, cy=0.3)
    wx, wy, wr = 0.5, 0.29, 0.17                                # the great window onto the habitats
    win = ell(wx, wy, wr)
    cv.over(vgrad('#02040c', '#101a3a', wy - wr, wy + wr), win)
    K.stars(cv, 40, region=lambda x, y: math.hypot(x - wx, y - wy) < wr * 0.95)
    K.planet(cv, wx + 0.07, wy + 0.08, 0.06, 'earth')
    K.ring_station(cv, wx - 0.06, wy - 0.05, s=0.12, tilt=-15)
    cv.shape(union(ring(wx, wy, wr, wr, 0.022), lines([[(wx - wr, wy), (wx + wr, wy)], [(wx, wy - wr), (wx, wy + wr)]], 0.008) * win),
             '#c9a24a', bevel=0.008, gloss=0.6)
    cv.add('#ffe9b0', poly([(wx - 0.1, wy + 0.1), (wx + 0.1, wy + 0.1), (wx + 0.2, 0.86), (wx - 0.2, 0.86)], soft=8.0) * 0.12)
    cv.over(vgrad('#3a3050', '#141020', 0.78, 1.0), band(0.78, 1.01))
    cv.mul(lines([[(0.5 + k * 0.03, 0.78), (0.5 + k * 0.2, 1.02)] for k in range(-12, 13)] + [[(XMIN, y), (XMAX, y)] for y in (0.81, 0.85, 0.9, 0.96)], 0.003), 0.3)
    cols = ['#b0303a', '#2f6fb0', '#2f8a5a', '#c08a2a', '#7a3ab0', '#2a9aa0', '#b05a2a', '#5a5ab0']
    kinds = ['ring', 'aerostat', 'dome', 'rock', 'crescent', 'cyl', 'dome', 'ring']
    xs = [0.12, 0.26, 0.74, 0.88] + ([-0.17, -0.03, 1.03, 1.17] if WIDE else [])
    cv.shape(rect(XMIN, 0.095, XMAX, 0.11), '#c9a24a', bevel=0.005, gloss=0.6)
    for i, x in enumerate(xs):
        b = poly([(x - 0.05, 0.1), (x + 0.05, 0.1), (x + 0.05, 0.62), (x, 0.58), (x - 0.05, 0.62)])
        cv.shape(b, vgrad(lighten(cols[i], 0.15), darken(cols[i], 0.3), 0.1, 0.62), bevel=0.012, gloss=0.25)
        cv.flat(b * band(0.13, 0.145), '#f1cc5a', 0.9)
        cv.shape(emblem(kinds[i], x, 0.3, 0.028), '#f6f0e0', bevel=0.004, shadow=0, outline=0.3, gloss=0.5)
    cv.shape(poly([(0.42, 0.69), (0.58, 0.69), (0.55, 0.86), (0.45, 0.86)]), '#4a3a5a', bevel=0.012)
    cv.shape(rect(0.4, 0.86, 0.6, 0.89), '#5a4a6a', bevel=0.006)
    X.book(cv, 0.5, 0.63, 0.34, cover='#2a2a6a')
    return fin(cv, 'silver', 'silver')


ICONS['fb10_sol_born_registry'] = fb10_sol_born_registry


def gaia_memorial_gardens():
    cv = Canvas(4218)
    K.sky(cv, 'jungle', clouds=0.35, horizon=0.6)
    cv.add('#fff6d0', np.clip(1 - np.hypot(XN - 0.8, YN - 0.1) / 0.6, 0, 1) ** 2 * 0.5)
    K.mountains(cv, 0.56, '#7a9ab0', n=4, height=0.17, snow=True)
    X.terraces(cv, y0=0.52, y1=1.02, n=6, col='#5fae5a', water='#8fd0e8')
    kinds = [('pine', '#2f6a4a'), ('round', '#4f9a3c'), ('palm', '#3f8a3c'), ('round', '#8ab83a'), ('pine', '#3a7a5a')]
    for i, (kind, leaf) in enumerate(kinds):                            # each terrace keeps a different biome
        yb = 0.52 + 0.5 * (i + 1) / 6.0 + 0.006
        for x in np.arange(XMIN + 0.04 + 0.05 * (i % 2), XMAX, 0.17 + 0.03 * i):
            if abs(x - 0.5) > 0.12 + 0.03 * i:
                K.tree(cv, x, yb + 0.25 * (x - 0.5) ** 2, 0.06 + 0.02 * i, kind=kind, leaf=leaf)
    fall = poly([(0.47, 0.6), (0.53, 0.6), (0.6, 1.02), (0.4, 1.02)], soft=2.0)       # water from the grove down every terrace
    cv.over(vgrad('#dff6ff', '#8fd0e8', 0.6, 1.0), fall * 0.8)
    cv.add('#ffffff', fall * np.clip((noise(cv.rng, 30, 2) - 0.5) * 3, 0, 1) * 0.4)
    cv.shape(ell(0.5, 0.6, 0.22, 0.045), '#8a8a7a', bevel=0.012)
    cv.shape(ell(0.5, 0.592, 0.19, 0.032), '#5a8a3a', bevel=0.01, shadow=0)
    for x in (0.34, 0.66):
        K.tree(cv, x, 0.6, 0.16, kind='round', leaf='#3f8a3c')
    K.tree(cv, 0.5, 0.6, 0.5, kind='round', leaf='#4fa040')                            # the central grove's great tree
    cv.add('#fff2b0', ell(0.42, 0.2, 0.12, 0.08, soft=10.0) * 0.25)
    return fin(cv, 'silver', 'silver')


ICONS['gaia_memorial_gardens'] = gaia_memorial_gardens


def sol_defense_command():
    cv = Canvas(4219)
    cv.fill(vgrad('#04070d', '#0c141e'))
    for x in np.arange(XMIN + 0.02, XMAX, 0.16):                                     # the sensor wall
        for y, h in ((0.14, 0.12), (0.3, 0.1)):
            pm = rect(x, y, x + 0.14, y + h)
            cv.shape(pm, '#0e2430', bevel=0.004, shadow=0, outline=0.5)
            c = '#ffb04a' if (int(x * 10) + int(y * 10)) % 3 == 0 else '#3ad8ff'
            cv.add(c, lines([[(x + 0.01, y + h * 0.7 - 0.04 * cv.rng.random()), (x + 0.05, y + h * 0.4), (x + 0.09, y + h * 0.6), (x + 0.13, y + h * 0.3)]], 0.003) * 0.5)
            cv.add(c, pm * 0.08)
    cv.shape(rect(0.26, 0.04, 0.74, 0.085), '#c9a24a', bevel=0.008, gloss=0.6)          # THE SUN HOLDS
    cv.mul(lines([[(0.3 + 0.024 * k, 0.052), (0.3 + 0.024 * k, 0.073)] for k in range(17)], 0.006), 0.45)
    cx, cy = 0.5, 0.55
    cv.add('#3ad8ff', poly([(0.2, 0.78), (0.8, 0.78), (0.95, 0.3), (0.05, 0.3)], soft=12.0) * 0.08)
    orb = [epts(cx, cy, r, r * 0.32, 0, 360, 90) for r in (0.07, 0.12, 0.18, 0.26, 0.36)]
    cv.add('#3ad8ff', np.clip(blur(lines(orb, 0.004), 0.006) * 2, 0, 1) * 0.5 + lines(orb, 0.003) * 0.6)
    for o, k in zip(orb, (10, 50, 75, 20, 62)):
        lamps(cv, [o[k]], '#bff4ff', 0.008, 0.02)
    flare(cv, cx, cy, 0.018, '#ffe9a0', rays=0.4)
    trk = epts(cx + 0.5, cy - 0.3, 0.55, 0.42, 150, 205, 30)                           # an inbound track
    cv.add('#ff4a3a', dotm(trk[::2], 0.004) * 0.9)
    cv.shape(poly([(trk[-1][0] - 0.01, trk[-1][1] - 0.02), (trk[-1][0] + 0.02, trk[-1][1]), (trk[-1][0] - 0.01, trk[-1][1] + 0.02)]), '#ff4a3a', bevel=0.003, shadow=0)
    cv.shape(ell(cx, 0.8, 0.42, 0.09), '#1a2430', bevel=0.02, gloss=0.4)
    cv.add('#3ad8ff', ring(cx, 0.8, 0.4, 0.08, 0.006) * 0.8)
    cv.shape(poly([(cx - 0.2, 0.86), (cx + 0.2, 0.86), (cx + 0.14, 1.02), (cx - 0.14, 1.02)]), '#0e141c', bevel=0.01)
    for (x, s) in ((0.1, 0.5), (0.24, 0.42), (0.76, 0.44), (0.9, 0.52)) + (((-0.12, 0.46), (1.12, 0.48)) if WIDE else ()):
        m = X.figure(x, 1.06, s, robe=False)
        cv.shape(m, '#0a0e14', bevel=0.01, shadow=0, outline=0.4)
        cv.add('#3ad8ff', sub(m, shift(m, 0.006 if x < 0.5 else -0.006, 0.004)) * 0.6)
    for x in ((-0.2, 1.2) if WIDE else (0.06, 0.94)):
        cv.glow(ell(x, 0.06, 0.015), '#ff3a2a', 0.04, 0.9)
    return fin(cv, 'silver', 'silver')


ICONS['sol_defense_command'] = sol_defense_command


def fb6_cislunar_shipwright_assembly():
    cv = Canvas(4220)
    K.space(cv, '#06101c', neb='#1a2c48', nstars=60)
    K.planet(cv, -0.12 if WIDE else 0.1, 0.82, 0.16, 'earth')
    K.planet(cv, 1.12 if WIDE else 0.86, 0.16, 0.05, 'moon')
    vx, vy, sc = 0.56, 0.5, 0.55                            # a lattice kilometres across, seen into its depth
    F = (XMIN + 0.08 if WIDE else 0.04, 0.12, XMAX - 0.08 if WIDE else 0.96, 0.9)
    B = tuple(vx + (F[i] - vx) * sc if i % 2 == 0 else vy + (F[i] - vy) * sc for i in range(4))
    nx_ = 8 if WIDE else 5
    gx = lambda R, t: R[0] + (R[2] - R[0]) * t
    gy = lambda R, t: R[1] + (R[3] - R[1]) * t
    back = [[(gx(B, t), B[1]), (gx(B, t), B[3])] for t in np.linspace(0, 1, nx_ + 1)] + [[(B[0], gy(B, t)), (B[2], gy(B, t))] for t in np.linspace(0, 1, 5)]
    cv.add('#6a8ab0', lines(back, 0.003) * 0.45)
    conn = [[(F[a], F[b]), (B[a], B[b])] for a in (0, 2) for b in (1, 3)] + [[(gx(F, t), F[1]), (gx(B, t), B[1])] for t in np.linspace(0, 1, nx_ + 1)]
    cv.add('#8aa8c8', lines(conn, 0.003) * 0.5)
    def hull(y, x0, x1, h, done):
        body = union(rrect(x0, y - h, x1, y + h, h * 0.9), ell(x1, y, h * 2.2, h))
        if done:
            cv.shape(body * (XN < x0 + (x1 - x0) * done), K.HULL, bevel=h * 0.7, gloss=0.6)
        cv.shape(lines([[(x, y - h * 1.05), (x, y + h * 1.05)] for x in np.arange(x0 + (x1 - x0) * done, x1 + h * 2, h * 0.9)] + [[(x0, y), (x1 + h * 2, y)]], 0.005),
                 '#c8a060', bevel=0.002, shadow=0.1, outline=0.4, ow=0.004)
        sx = x0 + (x1 - x0) * done
        cv.glow(ell(sx, y - h, 0.01), '#ffb04a', 0.03, 1.0)
        lamps(cv, [(sx, y - h)], '#fff0c0', 0.005, 0.02)
        cv.shape(ell(x0, y, h * 0.5, h * 1.25), K.SLATE, bevel=0.006)
    hull(0.62, 0.08 if not WIDE else -0.05, 0.86 if not WIDE else 1.0, 0.05, 0.62)
    hull(0.36, 0.30, 0.78, 0.03, 0.25)
    front = [[(gx(F, t), F[1]), (gx(F, t), F[3])] for t in np.linspace(0, 1, nx_ + 1)] + [[(F[0], gy(F, t)), (F[2], gy(F, t))] for t in (0, 1)]
    cv.shape(lines(front, 0.008), K.STEEL, bevel=0.003, shadow=0.15, outline=0.45, ow=0.004, gloss=0.6)
    lamps(cv, [(gx(F, t), y) for t in np.linspace(0, 1, nx_ + 1) for y in (F[1], F[3])], '#ff6a5a', 0.005, 0.015)
    return fin(cv, 'silver', 'silver')


ICONS['fb6_cislunar_shipwright_assembly'] = fb6_cislunar_shipwright_assembly


def fb6_jovian_volatiles_consortium():
    cv = Canvas(4221)
    K.space(cv, '#0a0610', neb='#2a1430', nstars=60)
    if WIDE:
        K.planet(cv, -0.1, 0.16, 0.035, 'io')
    cv.add('#b05aff', np.clip(blur(ring(0.5, 2.1, 1.95, 1.8, 0.05), 0.04) * 1.5, 0, 1) * 0.3)    # the radiation belt
    cv.add('#ffb070', np.clip(1 - np.abs(np.hypot(XN - 0.5, YN - 2.1) - 1.56) / 0.05, 0, 1) * 0.6)
    K.planet(cv, 0.5, 2.1, 1.55, 'jupiter', light=(-0.3, -0.9), ring=False)
    limb_y = lambda x: 2.1 - math.sqrt(1.55 ** 2 - (x - 0.5) ** 2)
    path = [(x, limb_y(x) + 0.012 - 1.3 * max(0.0, x - 0.25) ** 2) for x in np.linspace(-0.3, 0.68, 60)]   # skim, fill, climb out
    wake = line(path, 0.012, soft=2.0)
    cv.glow(wake, '#ff8ac0', 0.03, 0.8)
    cv.add('#ffe0f0', wake * np.clip((XN + 0.3) / 1.0, 0, 1) * 0.7)
    tx, ty = 0.9, 0.14
    for dx in (-0.06, 0.0, 0.06):
        cv.shape(ell(tx + dx, ty, 0.03), K.STEEL, bevel=0.018, gloss=0.6)
    cv.shape(rect(tx - 0.1, ty - 0.006, tx + 0.1, ty + 0.006), K.SLATE, bevel=0.003, shadow=0)
    lamps(cv, [(tx + 0.1, ty)], '#ff6a5a', 0.005)
    x, y = path[-1]
    a = math.degrees(math.atan2(path[-1][1] - path[-4][1], path[-1][0] - path[-4][0]))
    s = 0.3
    craft(cv, x, y, s, a=a, hull='#e6e0d6', trim='#c84a2a', flame='#ffb04a')
    scoop = poly(rp([(x + s * 0.42, y - s * 0.07), (x + s * 0.72, y - s * 0.17), (x + s * 0.72, y + s * 0.17), (x + s * 0.42, y + s * 0.07)], a, x, y))
    cv.glow(scoop, '#ff8ac0', 0.03, 0.7)
    cv.shape(scoop, vgrad('#ffd0a0', '#c84a2a', y - s * 0.2, y + s * 0.2), bevel=0.008, gloss=0.5)
    return fin(cv, 'silver', 'silver')


ICONS['fb6_jovian_volatiles_consortium'] = fb6_jovian_volatiles_consortium


def fb10_trojan_deep_time_vault():
    cv = Canvas(4222)
    K.space(cv, '#07060c', neb='#2a1a10', nstars=90)
    flare(cv, -0.16 if WIDE else 0.1, 0.5, 0.012, '#fff0c8', rays=0.6)
    K.planet(cv, 1.08 if WIDE else 0.86, 0.17, 0.05, 'jupiter')
    ax, ay, ar = 0.5, 1.0, 0.62
    pts = [(ax + ar * 1.25 * (1 + 0.06 * math.sin(5 * t) + 0.04 * math.cos(9 * t + 1)) * math.cos(t),
            ay + ar * 0.78 * (1 + 0.05 * math.cos(7 * t)) * math.sin(t)) for t in np.linspace(0, 6.283, 90)]
    rock = poly(pts, soft=1.0)
    col = full3('#6a5e54') * (0.7 + 0.6 * noise(cv.rng, 14, 4)[..., None])
    cv.shape(rock, col, bevel=0.09, depth=1.3, gloss=0.12)
    for (x, y, r) in ((0.12, 0.62, 0.05), (0.88, 0.7, 0.06), (0.3, 0.9, 0.04), (0.75, 0.92, 0.035), (-0.12, 0.8, 0.05), (1.1, 0.85, 0.05)):
        cv.shape(ell(x, y, r, r * 0.45), '#4a4038', bevel=0.012, depth=-1, shadow=0, outline=0.2, gloss=0)
    dx, dy = 0.5, 0.58                                     # the portal cut into the rock face
    cv.shape(rect(dx - 0.2, dy - 0.2, dx + 0.2, dy + 0.24), '#3a332c', bevel=0.02, depth=-1.2, shadow=0, gloss=0)
    cv.shape(rect(dx - 0.165, dy - 0.165, dx + 0.165, dy + 0.205), '#2a241f', bevel=0.012, depth=-1, shadow=0, gloss=0)
    cv.glow(ell(dx, dy, 0.15), '#ffcf5a', 0.05, 0.5)
    cv.shape(ell(dx, dy, 0.15), agrad('#fff0b0', '#a8701c', 50), bevel=0.03, gloss=0.8)
    cv.mul(union(*[ring(dx, dy, r, r, 0.0025) for r in np.arange(0.035, 0.145, 0.012)]), 0.25)
    cv.shape(ell(dx, dy, 0.03), '#c99a3a', bevel=0.012, gloss=0.8, shadow=0)
    tk = [[(dx + 0.06 * math.cos(math.radians(a)), dy + 0.06 * math.sin(math.radians(a))), (dx + 0.13 * math.cos(math.radians(a)), dy + 0.13 * math.sin(math.radians(a)))]
          for a in range(0, 360, 26)]
    cv.mul(lines(tk, 0.003), 0.4)
    lamps(cv, [(dx - 0.2, dy - 0.23), (dx + 0.2, dy - 0.23)], '#ffe9a0', 0.006)
    m = X.figure(dx + 0.27, dy + 0.24, 0.12, robe=False)
    cv.shape(m, '#f2f2f2', bevel=0.006, gloss=0.5, shadow=0.3)
    cv.shape(ell(dx + 0.27, dy + 0.24 - 0.108, 0.009), '#ffcf5a', bevel=0.003, shadow=0, gloss=0.9)
    return fin(cv, 'silver', 'silver')


ICONS['fb10_trojan_deep_time_vault'] = fb10_trojan_deep_time_vault


def noosphere_archive():
    cv = Canvas(4223)
    K.sky(cv, 'night', clouds=0.2, horizon=0.84)
    cv.add('#7a3ab0', np.clip(1 - YN / 0.45, 0, 1) * noise(cv.rng, 3, 3) * 0.45)
    rng = cv.rng
    nodes = [(XMIN + 0.04 + (XMAX - XMIN - 0.08) * rng.random(), 0.06 + 0.26 * rng.random()) for _ in range(int(16 * (XMAX - XMIN)))]
    links = sorted({tuple(sorted((i, j))) for i, p in enumerate(nodes)
                    for j in sorted(range(len(nodes)), key=lambda j: math.hypot(nodes[j][0] - p[0], nodes[j][1] - p[1]))[1:4]})
    sx, sy = 0.5, 0.3
    roots = [(sx, sy)] + [(x, 0.7 + 0.05 * rng.random()) for x in np.arange(XMIN + 0.07, XMAX, 0.19)]
    threads = []
    for (x0, y0) in roots:                                     # every city sends its thoughts upward
        tgt = min(nodes, key=lambda p: abs(p[0] - x0) + 0.5 * abs(p[1] - 0.2))
        threads.append([(x0 + (tgt[0] - x0) * t + 0.03 * math.sin(t * 6 + x0 * 9) * (1 - t), y0 + (tgt[1] - y0) * t) for t in np.linspace(0, 1, 30)])
    tm = lines(threads, 0.003, soft=1.2)
    cv.add('#c08aff', np.clip(blur(tm, 0.006) * 2, 0, 1) * 0.5 + tm * 0.5)
    X.network(cv, nodes, links, col='#b07aff', node=0.009, w=0.003)
    K.skyline(cv, base=0.86, x0=XMIN, x1=XMAX, n=20, hmin=0.06, hmax=0.2, col='#2a2a48', night=True)
    K.land(cv, '#1a1a2a', 0.86, rough=0.2)
    spire = poly([(0.43, 0.86), (0.45, 0.45), (0.5, 0.26), (0.55, 0.45), (0.57, 0.86)])
    cv.glow(spire, '#7fe0ff', 0.08, 0.7)
    cv.shape(spire, vgrad('#e8fbff', '#3a6ad0', 0.26, 0.86), bevel=0.02, depth=1.5, gloss=0.9)
    cv.flat(poly([(0.5, 0.26), (0.55, 0.45), (0.57, 0.86), (0.5, 0.86)]), '#2a3a90', 0.35)
    cv.add('#ffffff', lines([[(0.44, y), (0.56, y)] for y in np.arange(0.5, 0.84, 0.05)], 0.003) * spire * 0.4)
    for x in (0.34, 0.66):
        cv.shape(poly([(x - 0.04, 0.86), (x - 0.025, 0.66), (x, 0.58), (x + 0.025, 0.66), (x + 0.04, 0.86)]), vgrad('#bfefff', '#3a5ab0', 0.58, 0.86), bevel=0.012, gloss=0.8)
    lamps(cv, [(sx, sy)], '#ffffff', 0.01, 0.05)
    return fin(cv, 'silver', 'silver')


ICONS['noosphere_archive'] = noosphere_archive


if __name__ == '__main__':
    from sheet import run
    run('icons_fbs2', 'fbs2', procs=6)
