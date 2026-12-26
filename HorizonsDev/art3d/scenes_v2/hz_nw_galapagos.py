# -*- coding: utf-8 -*-
"""Galapagos: a big island of shield volcanoes shaped like upturned soup bowls with wide calderas (Isabela), black lava
that ran down to the sea, thin green highlands; in front the red spatter cone Bartolome with its pinnacle and the two golden
beaches back to back, and the split Kicker Rock; turquoise shallows and surf.

The sea around is a blended picture 1 above the origin; the game's own sea lies at -5.8 and hides what is below it, so the
islands simply go down steeply under that picture."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import extras as ex       # noqa: E402
import k_water as kw      # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

NAME = 'hz_nw_galapagos'
TERRAINS = ['coast_tropical', 'sea_tropical']
Z0 = 1.0                                                                    # height of the painted sea
SHIELDS = [(-36.0, 21.0, 46.0, 24.0, 0.33, 3), (24.0, 44.0, 41.0, 19.0, 0.35, 5), (64.0, 62.0, 21.0, 10.0, 0.30, 8), (-70.0, 62.0, 20.0, 10.0, 0.30, 9)]     # x, y, radius, height, caldera
PROFILE = PchipInterpolator([0, 0.30, 0.40, 0.48, 0.60, 0.74, 0.88, 1.0, 1.5], [0.93, 0.975, 1.0, 0.90, 0.60, 0.33, 0.14, 0.0, -0.30])
KICKER = [(-44.0, -49.0, 8.6, 4.6, 17.0), (-32.5, -50.5, 2.5, 3.4, 14.5)]
SPIKE = (20.5, -57.0)
AXIS = (43.5, -42.5, math.radians(14))                                      # middle and direction of the sandy neck of Bartolome


def polar_noise(a, k, o, seed):
    return fbm(np.cos(a) * k + seed, np.sin(a) * k - seed, 1.0, o, seed)


def shield(X, Y, s):
    cx, cy, R, h, rc, seed = s
    x, y = X - cx, Y - cy
    a, r = np.arctan2(y, x), np.hypot(x, y)
    q = r / (R * (1 + 0.20 * polar_noise(a, 1.2, 3, seed) + 0.09 * polar_noise(a, 4.0, 3, seed + 1)))
    z = h * PROFILE(np.clip(q, 0, 1.5)) - 0.5 * h * np.clip(q - 1.5, 0, 9)
    qc = r / (R * rc * (1 + 0.10 * polar_noise(a, 1.6, 3, seed + 2)))
    floor = h * 0.46 + 0.7 * fbm(X, Y, 1 / 7.0, 3, seed)
    wall = floor + h * 0.50 * sstep(0.80, 1.03, qc) + 0.15 * h * sstep(0.62, 0.70, qc + 0.12 * polar_noise(a, 1.0, 2, seed + 6))         # a terrace half way up
    return np.where(qc < 1.25, np.minimum(z, wall), z), q, qc, a


def islets(X, Y):
    """Bartolome: the red cone in the east, a low hill in the west, the sandy neck with its two bays between them."""
    wx, wy = warp(X, Y, 1.8, 1 / 9.0, 61, 4)

    def hump(cx, cy, a, b, h, p, t=0.0):
        c, s = math.cos(t), math.sin(t)
        u, v = ((wx - cx) * c + (wy - cy) * s) / a, (-(wx - cx) * s + (wy - cy) * c) / b
        q = np.hypot(u, v)
        return np.where(q < 1, h * (1 - np.clip(q, 0, 1) ** p), -6 * (q - 1) * min(a, b) / 10.0), q
    cone, qc = hump(63, -38, 18.5, 16.0, 13.5, 0.95, 0.2)
    a = np.arctan2(wy + 38, wx - 63)
    cone = cone + sstep(0.0, 0.3, qc) * sstep(1.0, 0.6, qc) * 2.2 * (fbm(np.cos(a) * 3.2, np.sin(a) * 3.2, 1.0, 4, 63, 0.6))          # gullies in the ash
    cone = np.minimum(cone, 11.6 - 2.6 * sstep(0.16, 0.02, qc))                                # the small crater on top
    part, qp = hump(55, -28.5, 6.5, 5.5, 6.5, 1.0)
    hill, qh = hump(26, -47.5, 10.5, 8.5, 6.0, 1.35, -0.3)
    c, s = math.cos(AXIS[2]), math.sin(AXIS[2])
    u, v = (X - AXIS[0]) * c + (Y - AXIS[1]) * s, -(X - AXIS[0]) * s + (Y - AXIS[1]) * c
    half = 2.8 + 4.6 * (np.minimum(np.abs(u + 0.6), 11.0) / 10.0) ** 2.1       # an hourglass: two crescent bays back to back
    end = np.maximum(np.abs(u + 0.6) - 9.0, 0) + 0.8 * fbm(X, Y, 1 / 4.0, 3, 64) * (np.abs(u) > 7)
    neck = np.maximum(1.9 * (1 - np.abs(v / half) ** 2.0) - 0.10 * np.maximum(end, 0) ** 2, -6.0)
    qn = np.abs(v / half) + 0.05 * np.maximum(end, 0) ** 2
    return smax(smax(np.maximum(cone, part), hill, 0.8), neck, 0.5), np.minimum(qc, qp), qh, qn, v


def rocks():
    out = []
    for k, (x, y, a, b, h) in enumerate(KICKER):
        T = ex.Turned([(1.0, 0), (0.97, 0.4 * h + 10), (0.88, 0.75 * h + 10), (0.66, 0.93 * h + 10), (0.30, h + 10), (0, h + 10.4)], 224, 160, 11 + k)
        T.plan(a, b, 4.6, 0.22)
        T.rad = T.rad * (1 + 0.16 * T.ring(4, 0.09, 3, 1) + 0.26 * (T.ring(11, 0.035, 4, 2, 1) - 0.45)) * (1 + 0.03 * np.sin(T.z * 1.5 + 2 * T.ring(3, 0.2, 2, 3)))
        T.z = T.z + sstep(0.62, 0.95, T.S) * (3.2 * T.flat(8.0, 3, 6) + 0.18 * T.rad * np.cos(T.TH - 2.6))          # a ragged top that leans
        T.build((x, y, Z0 - 10.0), (0.0, 0.0) if k == 0 else (1.5, 0.4))
        top = sstep(0.35, 0.75, T.N[..., 2])
        tone = 0.9 * T.ring(6, 0.35, 5, 4) * (1 - top) + 1.1 * T.flat(5.0, 5, 8) * top
        c = lerp('#93765a', '#5a4534', np.clip(0.5 + tone, 0, 1))
        c = lerp(c, '#b9a98c', 0.55 * sstep(0.45, 0.85, T.N[..., 2]) * sstep(-0.2, 0.2, T.flat(4.0, 3, 7)))
        c = lerp(c, '#d8cfbb', 0.45 * sstep(0.12, 0.35, T.ring(18, 0.03, 3, 5)) * sstep(7, 13, T.z - 10))
        c = lerp(c, '#26211d', 0.85 * sstep(4.0, 1.2, T.z - 10.0))
        out.append((T, c, (150 if k == 0 else 90, 110), 20 if k == 0 else 12, 12 if k == 0 else 9))
    T = ex.Turned([(3.6, 0), (3.2, 10), (2.7, 14), (2.0, 18.5), (1.0, 22.5), (0.35, 24.5), (0, 25)], 192, 128, 21)
    T.plan(1.0, 0.72, 2.6, 0.5)
    T.rad = T.rad * (1 + 0.20 * T.ring(5, 0.22, 4, 1) + 0.12 * (T.ring(9, 0.12, 4, 2, 1) - 0.4))
    T.build((SPIKE[0], SPIKE[1], Z0 - 10.0), (-3.4, 0.6))
    c = lerp('#7d5f48', '#4b382c', np.clip(0.5 + T.ring(6, 0.4, 5, 3), 0, 1))
    c = lerp(c, '#26211d', 0.85 * sstep(4.0, 1.2, T.z - 10.0))
    out.append((T, c, (90, 100), 11, 8))
    return out


def build(n=768):
    L = Land(n, 180, 9)
    X, Y, dx = L.X, L.Y, L.dx
    h = np.full(X.shape, -40.0)
    q, qc, best = np.full(X.shape, 9.0), np.full(X.shape, 9.0), np.full(X.shape, -99.0)
    flow = np.zeros(X.shape)
    for s in SHIELDS:
        z, qi, ci, a = shield(X, Y, s)
        # tongues of lava that start at the rim and widen towards the sea
        t = 0.55 * polar_noise(a + 0.25 * fbm(X, Y, 1 / 16.0, 3, s[5]), 3.2, 4, s[5] + 30) + 0.35 * fbm(X, Y, 1 / 9.0, 4, s[5] + 31)
        on = z > best
        flow = np.where(on, t, flow)
        q, qc, best = np.where(on, qi, q), np.where(on, ci, qc), np.maximum(best, z)
        h = smax(h, z, 5.0)
    young = sstep(0.0, 0.045, flow - 0.13 + 0.26 * np.clip(q - 0.38, 0, 0.6)) * sstep(0.34, 0.44, q)           # narrow at the rim, wide at the sea
    rough = L.ridges(9, 5, 1) - 0.45
    h = h + sstep(-1, 5, h) * (1.5 * rough * sstep(0.32, 0.5, q) + 0.9 * young * (0.6 + 1.2 * (L.ridges(3.4, 4, 2) - 0.45)))
    b, qb, qh, qn, vn = islets(X, Y)
    bart = b > h
    h = np.maximum(h, b + sstep(0.5, 3, b) * 0.7 * rough * (qn > 1))
    # ---- shore: distance on land (+) and out at sea (-)
    out = np.maximum(ndi.distance_transform_edt(h > 0), 0) * dx - ndi.distance_transform_edt(h <= 0) * dx
    L.H = np.where(h > 0, Z0 + h, Z0 + 2.3 * np.minimum(out, 0))
    level = np.maximum(L.H, Z0)
    L.D = level - L.H                                                       # the light sees the sea as a plain
    L.alpha = (L.H > Z0 - 14.5).astype(float)
    crowd = ex.Crowd(L, NAME, 256)
    items = rocks()
    # ---- colours of the land
    N = normals(ndi.gaussian_filter(level, 0.6 / dx), dx, 0.8)
    z = h
    tan = tint(lerp('#8d7a55', '#a8956a', np.clip(0.5 + L.noise(17, 4, 3), 0, 1)), 1 + 0.16 * L.photo('scrub', 30))
    old = tint(lerp('#4d4038', '#6a5646', np.clip(0.5 + L.noise(9, 5, 4), 0, 1)), 1 + 0.24 * L.photo('basalt', 28))
    col = lerp(old, tan, sstep(-0.12, 0.22, L.noise(15, 5, 5) + 0.10))
    green = tint(lerp('#53662f', '#8b924c', np.clip(0.5 + L.noise(12, 4, 6), 0, 1)), 1 + 0.16 * L.photo('lush', 30))
    south = np.clip(0.55 - 0.55 * N[..., 1] * 2.0 + 0.3 * N[..., 0], 0, 1)
    top = np.where(bart, 0, sstep(0.80, 0.60, q + 0.30 * L.noise(14, 5, 7)) * sstep(0.34, 0.42, q))
    wood = top * (0.25 + 0.75 * south) * sstep(-0.12, 0.16, L.noise(20, 4, 8) + 0.05) * (1 - young)
    col = lerp(col, green, np.clip(1.15 * wood, 0, 1))
    black = tint(lerp('#161517', '#2c2829', np.clip(0.5 + 0.9 * L.noise(6, 5, 9), 0, 1)), 1 + 0.35 * L.photo('basalt', 24, 1))
    col = lerp(col, black, 0.96 * young * (1 - bart))
    cal = sstep(1.04, 0.92, qc) * (1 - bart)
    crater = tint(lerp('#6e5a48', '#8f7558', np.clip(0.5 + L.noise(7, 4, 10), 0, 1)), 1 + 0.25 * L.photo('cliff', 24))
    col = lerp(col, crater, cal)
    col = lerp(col, black, cal * sstep(0.74, 0.62, qc + 0.16 * L.noise(6, 4, 11)))
    # Bartolome
    ash = lerp('#7e4a34', '#b0714a', np.clip(0.5 + 1.1 * L.noise(6, 5, 12), 0, 1))
    ash = lerp(ash, '#4f2f26', sstep(-0.05, 0.30, L.noise(5, 5, 13)) * 0.85)
    ash = lerp(ash, '#c04f2c', 0.55 * sstep(0.34, 0.10, qb + 0.1 * L.noise(4, 3, 17)))              # fresh red cinder round the vent
    ash = tint(ash, 1 + 0.2 * L.photo('pebble', 22))
    low = lerp(ash, black, sstep(4.6, 1.6, h + 3 * L.noise(6, 4, 14)))
    col = lerp(col, low, bart.astype(float))
    sand = tint(np.broadcast_to(C('#ecc987'), col.shape), 1 + 0.05 * L.photo('sand', 20))
    beach = bart * sstep(1.05, 0.95, qn) * sstep(3.4, 2.4, h)
    col = lerp(col, sand, beach)
    col = lerp(col, tint(green, 0.9), bart * sstep(1.25, 0.75, np.abs(vn + 0.9 * L.noise(4, 3, 15))) * (qn < 0.9))
    other = (1 - bart) * sstep(0.10, 0.28, L.noise(19, 3, 16)) * (1 - young)               # some pale beaches on the big island too
    col = lerp(col, tint(sand, 0.92), other * sstep(2.6, 1.0, out) * (out > 0))
    wetrock = sstep(1.5, 0.3, h) * (1 - np.maximum(beach, other))
    col = lerp(col, '#17181a', 0.75 * wetrock)
    tc, cov = L.trees(wood * 0.75, 2.4, 1.2, 1.5, dark='#38521f', light='#6f8a3c')
    col = lerp(col, tc, 0.8 * cov)
    # ---- the sea
    land = out > 0
    solid = land.copy()
    for T, c, tx, seg, nr in items:
        crowd.add(T, c, tx, seg, nr)
        solid |= T.stamp(L, 1.0) > Z0
    d = ndi.distance_transform_edt(~solid) * dx + 0.9 * L.noise(7, 4, 20) + 1.6 * L.noise(22, 3, 21)
    crowd.cast()
    L.D = np.maximum(L.D, level - L.H)
    sandy = kw.blur(np.maximum(beach, other * sstep(2.6, 1.0, out) * (out > 0)), 5.0 / dx)
    sandy = np.clip(sandy * 3.2 + 0.5 * sstep(46, 20, np.hypot(X - 42, Y + 42)), 0, 1)
    reach = 4.6 + 10.0 * sandy + 5.0 * L.noise(26, 3, 22)
    t = np.clip(d / np.maximum(reach, 3.0), 0, 3)
    shal = lerp(np.broadcast_to(C('#3aa39d'), col.shape), '#6fd6c6', sandy)
    sea = lerp(shal, '#1f7f97', sstep(0.15, 0.95, t))
    sea = lerp(sea, '#1b4f7c', sstep(0.8, 1.9, t))
    reef = sstep(0.05, 0.30, L.noise(6, 5, 23)) * sstep(0.1, 0.4, t) * sstep(1.4, 0.8, t)
    sea = lerp(sea, '#2b5f5c', 0.55 * reef)
    rip = kw.ripples(X, Y)
    sea = np.clip(sea + (0.035 + 0.03 * sstep(0.6, 1.6, t))[..., None] * rip[..., None] * np.array([0.8, 1.0, 1.0]), 0, 1)
    gy, gx = np.gradient(kw.blur(d, 2.0 / dx), dx)
    expo = np.clip(0.55 + 0.55 * (gy * 0.8 + gx * 0.15), 0.12, 1) * (1 - 0.55 * sandy)       # swell from the south; the bays are calm
    br = fbm(X, Y, 1 / 3.4, 4, 24)
    foam = sstep(1.5, 0.3, d + 0.9 * br) * (0.55 + 0.45 * expo)
    foam = np.maximum(foam, 0.95 * expo * np.exp(-((d - 2.3 - 1.4 * br) / 0.75) ** 2) * sstep(-0.22, 0.12, L.noise(9, 3, 25)))
    foam = np.maximum(foam, 0.65 * expo * np.exp(-((d - 4.6 - 1.8 * br) / 0.6) ** 2) * sstep(0.0, 0.25, L.noise(11, 3, 26)))
    sea = lerp(sea, '#fbfffe', np.clip(foam, 0, 1))
    Htop = np.maximum(crowd.top, Z0)
    S = shadow(Htop, dx, 0.12)
    A = ao(Htop, dx, 14.0)
    sea = sea * (1 - 0.42 * (1 - S))[..., None] * (1 - 0.35 * (1 - A))[..., None]
    alpha = np.maximum(sstep(2.1, 0.95, t + 0.25 * L.noise(14, 4, 27)), sstep(9.0, 6.5, d))
    alpha = np.maximum(alpha, 0.45 * (1 - S) * sstep(60, 20, d))
    alpha = alpha * sstep(90, 84, np.maximum(np.abs(X), np.abs(Y)))
    foamland = sstep(0.9, 0.1, h) * (h > -9) * (0.35 + 0.65 * sstep(-0.2, 0.2, br))
    col = lerp(col, '#f2f8f7', np.where(land, 0.80 * foamland, 0))
    col = np.where(land[..., None], col, sea)
    parts, tex = L.finish(NAME, col, nvert=2300, vweight=1 + 1.2 * (np.abs(out) < 3) + 1.0 * bart + 0.6 * (np.abs(qc - 0.95) < 0.2),
                          ambient=0.46, ao_strength=0.75, sharpen=0.45)
    crowd.finish(parts, tex, ambient=0.46)
    img = resize(kw.rgba(sea, alpha), 512)
    parts.append(kw.decal('sea', NAME + '_sea.dds', img, (-90, 90, -90, 90), 22, 22, Z0, 'blend', emissive=(0.05, 0.05, 0.05)))
    tex[NAME + '_sea.dds'] = (img, 'dxt5')
    return kw.sea(parts, tex, n, TERRAINS[0])


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
