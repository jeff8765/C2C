# -*- coding: utf-8 -*-
"""Ha Long Bay: steep karst islets like the humps of a dragon, grey cliffs streaked white, black and rust, jungle on their
tops and shoulders, a dark notch at the waterline, calm jade water and two junks with brown fan sails.

Water plot: the game's sea surface lies at z = -5.8 and hides everything below it. The islets are one height map (sea floor
-14) with a mesh of their own (k_rock.rock_mesh) and a texture seen along the line of sight (k_rock.Front); jade water,
reflections and shadows are one blended decal at z +1.4 (k_rock.Decal). Draft builds are drawn over a copy of the game's sea."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import trees_v2           # noqa: E402
import importlib          # noqa: E402
import k_rock             # noqa: E402
kr = importlib.reload(k_rock)       # an older pool keeps helper modules in memory

NAME = 'hz_nw_ha_long_bay'
TERRAINS = ['coast_tropical', 'coast']
FLOOR = -14.0
# x, y, half axes, turn, top, k (large = flat top), e (small = sheer foot)
HUMPS = [(-47, 43, 19.0, 13.5, 0.35, 63, 3.2, 0.44), (-27, 51, 14.0, 11.0, 0.1, 46, 2.7, 0.50), (-65, 34, 12.5, 10.5, 0.0, 39, 2.7, 0.50), (-37, 30, 11.0, 8.5, 0.3, 26, 2.6, 0.52), (-13, 56, 10.0, 8.0, 0.0, 28, 2.6, 0.52),
         (35, 48, 17.0, 13.0, -0.3, 56, 3.2, 0.44), (54, 41, 13.0, 10.5, 0.2, 39, 2.7, 0.50), (18, 56, 10.5, 9.0, 0.0, 32, 2.6, 0.52), (68, 35, 9.0, 8.0, 0.0, 23, 2.6, 0.52),
         (-3, 20, 10.5, 9.0, 0.4, 47, 3.4, 0.42), (9, 25, 9.5, 8.0, 0.0, 27, 2.6, 0.52),
         (55, -2, 12.5, 9.5, 0.35, 42, 3.2, 0.45), (43, -9, 8.5, 7.0, 0.1, 24, 2.6, 0.52), (68, 7, 7.5, 6.5, 0.0, 23, 2.6, 0.52),
         (-56, -11, 12.0, 9.5, -0.2, 41, 3.2, 0.45), (-43, -18, 8.0, 7.0, 0.2, 23, 2.6, 0.52), (-69, -18, 6.5, 5.5, 0.0, 18, 2.6, 0.52),
         (-14, -33, 6.2, 5.2, 0.0, 21, 3.2, 0.50), (34, -46, 6.8, 5.6, 0.3, 17, 2.6, 0.55), (-61, -49, 5.6, 4.8, 0.0, 13, 2.6, 0.55)]
JUNKS = [(12, -17, 1.0, 0.22), (-26, -57, 1.15, -0.28)]


def junk(F, x, y, s, yaw):
    """hull with a high stern and three batten sails, drawn with the bark strip of the tree texture (painted as cloth)"""
    u0, v0, u1, v1 = F.bark
    c, d = math.cos(yaw), math.sin(yaw)
    put = lambda p: np.array([x + s * (p[0] * c - p[1] * d), y + s * (p[0] * d + p[1] * c), 0.2 + s * p[2]])     # the water one sees is the decal at 1.4
    V, T, UV, K = [], [], [], []
    st = np.linspace(-7.0, 7.0, 9)
    for t in st:                                                                    # hull: ribs with keel, waterline and rail
        w = 1.9 * math.sqrt(max(0.04, 1 - (abs(t + 0.4) / 7.5) ** 2.6))
        rail = 3.1 + 1.3 * (abs(t) / 7.0) ** 2.4 + (1.5 if t < -4.5 else 0.0)
        V += [put(p) for p in ((t * 0.86, -0.7 * w, 0.0), (t, -w, rail), (t, w, rail), (t * 0.86, 0.7 * w, 0.0))]
        K += [0.16, 0.34, 0.44, 0.12]
        UV += [(u0 + 0.5 * (u1 - u0), v0 + 0.10 * (v1 - v0))] * 4
    for k in range(len(st) - 1):
        for q in range(3):
            a, b = 4 * k + q, 4 * (k + 1) + q
            T += [(a, b, b + 1), (a, b + 1, a + 1)]
    ang, rel = np.radians([101, 84, 66, 48, 30, 13]), [0.86, 1.0, 0.95, 0.83, 0.70, 0.58]
    for t, wd, h in ((5.6, 4.2, 11.0), (1.4, 5.6, 16.5), (-4.4, 3.6, 9.6)):             # tall narrow fans that open towards the stern
        o = len(V)
        V.append(put((t, 0.0, 4.4)))
        UV.append((u0, 0.5 * (v0 + v1)))
        K.append(0.62)
        for k, (q, r) in enumerate(zip(ang, rel)):
            V.append(put((t - wd * r * math.cos(q) / 0.62, -0.9 * math.sin(math.pi * k / 5.0), 4.4 + h * r * math.sin(q))))
            UV.append((u1, v0 + (v1 - v0) * (0.04 + 0.92 * k / 5.0)))
            K.append(1.0 - 0.09 * k)
        T += [(o, o + 1 + k, o + 2 + k) for k in range(5)]
    k = np.array(K)
    F.ms.append(mk.Mesh(np.array(V), np.array(T), np.array(UV), np.tile([0.0, 0.0, 1.0], (len(V), 1)), np.stack([k, k, k, np.ones(len(k))], 1)))


def build(n=768):
    L = Land(n, 180, 281)
    X, Y = L.X, L.Y
    wx = X + 2.4 * L.noise(17, 3, 1) + 1.1 * L.noise(5.5, 3, 2)
    wy = Y + 2.4 * L.noise(17, 3, 3) + 1.1 * L.noise(5.5, 3, 4)
    gut = sstep(0.62, 0.92, L.ridges(9.5, 3, 5))                                     # gullies: they run down the walls by themselves
    H, topm = np.full(X.shape, FLOOR), np.full(X.shape, 20.0)
    for x, y, a, b, turn, top, k, e in HUMPS:
        c, s = math.cos(turn), math.sin(turn)
        u, v = ((wx - x) * c + (wy - y) * s) / a, (-(wx - x) * s + (wy - y) * c) / b
        q = (np.abs(u) ** 2.4 + np.abs(v) ** 2.4) ** (1 / 2.4) * (1 + 0.10 * gut) + 0.04 * L.noise(4, 3, 6)
        z = FLOOR + (top - FLOOR) * np.clip(1 - np.clip(q, 0, None) ** k, 0, 1) ** e
        topm = np.where(z > H, top, topm)
        H = smax(H, z, 2.5)
    H = np.where(topm > 0, H, FLOOR)
    H = np.where(H < FLOOR + 1.2, FLOOR, H)
    crag = 3.4 * L.noise(8.0, 4, 7) + 2.6 * (L.ridges(10, 3, 8) - 0.5)
    H = H + sstep(6, 24, H) * crag * np.clip(topm / 45.0, 0.4, 1.1)
    L.H = H
    L.D = np.maximum(kr.SEA - H, 0)                                                # light and shade as over the real water
    # ---- limestone and jungle, painted as the camera sees them
    light = dict(ambient=0.54, ao_strength=0.68, ao_radius=14, sun=(1.06, 1.0, 0.90), sky=(0.88, 0.99, 1.10))
    f = kr.Front(L, H > FLOOR + 0.3, light, wall=0.50, crop=H > -7.0)
    z, nz, rel = f.P[..., 2], f.N[..., 2], f.P[..., 2] / f.see(topm)
    c = lerp('#e2dfd3', '#b7b4a8', 0.5 + 0.9 * f.noise3(9, 4, 9))
    c = lerp(c, '#fbf9f1', 0.70 * sstep(0.02, 0.36, f.noise3(4.6, 4, 10, 0, 0.14)))                                  # white lime streaks
    c = lerp(c, '#5e5d58', 0.62 * sstep(0.08, 0.46, f.noise3(3.6, 4, 11, 0, 0.10)))                                  # black rain streaks
    c = lerp(c, '#d8945c', 0.62 * sstep(0.10, 0.42, f.noise3(7.5, 3, 12, 0, 0.35)) * sstep(0.85, 0.35, rel))           # rust
    c = lerp(c, '#74716a', 0.50 * sstep(0.72, 0.94, f.noise3(8, 3, 13, 1, 0.22)))                                    # clefts
    c = tint(c, 1 + 0.18 * f.photo('cliff', 22) + 0.14 * f.photo('crag', 24))
    g = (nz - 0.24) + 0.95 * f.noise3(12, 4, 14, 0, 0.75) + 0.40 * (rel - 0.42) + 0.40 * (f.see(gut) - 0.30) * sstep(0.10, 0.3, rel)
    green = sstep(0.0, 0.12, g) * sstep(5.5, 10.0, z + 3.0 * f.noise3(5, 3, 15))
    tc, cov = f.crowns(2.0, 1.40, 16, '#1b3619', '#7fa34c')
    moss = lerp('#1c3819', '#3c6129', 0.5 + 0.9 * f.noise3(3.0, 3, 17))
    c = lerp(c, lerp(moss, tint(tc, 1 + 0.16 * f.noise3(11, 3, 18)), cov), 0.97 * green)
    c = lerp(c, lerp('#726d5e', '#474840', sstep(3.4, 1.8, z)), 0.85 * sstep(4.6, 3.2, z + 0.5 * f.noise3(5, 2, 19)))      # the notch, wet and dark
    c = lerp(c, '#4c8573', 0.75 * sstep(1.2, -1.2, z))                                                              # below the painted water: drowned rock
    f.paint(c, sharpen=0.5)
    # ---- crowns that break the outline
    F = trees_v2.Foliage(NAME, ['jungle', 'leafy', 'jungle', 'palm'], seed=81, bark='#c27a46', palettes={0: ('#1b3619', '#729a47', '#3d3324'), 1: ('#24401c', '#80a24c', '#4a3a28'), 2: ('#162f18', '#648f42', '#3d3324')})
    rng = np.random.default_rng(41)
    strip = F.img[:, 224:, :3]                                                       # the sails: brown cloth with dark battens
    yy = np.linspace(0, 1, strip.shape[0])[:, None]
    cloth = np.array([0.74, 0.44, 0.27]) * (1 + 0.10 * np.sin(yy * 23.0) + 0.05 * rng.normal(size=strip.shape[:2]))[..., None]
    strip[:] = np.where((np.abs(np.mod(yy * 6.0, 1.0) - 0.5) > 0.455)[..., None], np.array([0.27, 0.15, 0.09]), np.clip(cloth, 0, 1))
    w = (green * sstep(0.42, 0.62, nz) * (0.35 + 0.65 * sstep(0.55, 0.95, rel))).ravel()
    cum, seen = np.cumsum(w), []
    for _ in range(6000):
        q = int(np.searchsorted(cum, rng.random() * cum[-1]))
        p = f.P[q // f.tex, q % f.tex]
        s = rng.uniform(1.3, 2.3)
        if len(seen) >= 170:
            break
        if any((p[0] - o[0]) ** 2 + (p[1] - o[1]) ** 2 + (p[2] - o[2]) ** 2 < 6 for o in seen):
            continue
        seen.append(p)
        F.disc((p[0], p[1], p[2] + 0.30 * s), s, which=int(rng.integers(0, 3)), droop=0.45, tone=rng.uniform(0.78, 1.04))
    for x, y, s, yaw in JUNKS:
        junk(F, x, y, s, yaw)
    # ---- the sea: jade water, dark reflections before every cliff, shadows, a thin bright line at the rock
    shade = 1 - shadow(np.maximum(H, 1.4), L.dx)
    foot = H > 1.0
    d = ndi.distance_transform_edt(~foot) * L.dx
    rim = np.maximum(sstep(79, 55, L.R + 9 * L.noise(28, 4, 20)), sstep(9, 3, d + 2 * L.noise(6, 3, 31)))
    sea = kr.Decal(L)
    jade = lerp('#2b8f7c', '#6abd9b', sstep(-0.35, 0.45, L.noise(24, 4, 21)) * 0.55 + 0.45 * sstep(14, 2, d))
    sea.over(jade, (0.60 * sstep(36, 4, d + 7 * L.noise(17, 4, 22)) + 0.16) * rim)
    rip = 0.9 * L.noise(3.2, 3, 23) + 0.5 * np.sin(Y * 2.6 + 2.5 * L.noise(6, 3, 24))
    row = np.arange(L.n)[:, None] * np.ones((1, L.n))
    last = np.maximum.accumulate(np.where(foot, row, -1), axis=0)                     # nearest foot straight behind (north): its mirror image
    tall = np.where(last >= 0, np.take_along_axis(ndi.maximum_filter(H, int(9 / L.dx)), np.maximum(last, 0).astype(int), 0), 0)
    gap = (row - last) * L.dx
    refl = np.where((last >= 0) & ~foot, sstep(0.60, 0.08, (gap + 1.2 * rip) / np.clip(tall * 0.55, 5, 24)), 0)
    refl = L.blur(refl, 0.5)
    sea.over('#234838', 0.55 * refl * rim)
    sea.over('#0b2a30', 0.34 * shade * rim)
    line = sstep(1.5, 0.3, d + 0.7 * L.noise(4, 3, 25)) * sstep(-0.35, 0.2, L.noise(9, 3, 26))
    sea.over('#dcebe2', 0.50 * line * rim)
    glint = sstep(0.34, 0.60, L.noise(3.6, 3, 27) + 0.25 * np.sin(Y * 3.4 + 2 * L.noise(7, 3, 28))) * sstep(-0.1, 0.4, L.noise(30, 3, 29))
    sea.over('#c4e6d6', 0.30 * glint * rim * (1 - refl))
    for x, y, s, yaw in JUNKS:                                                       # the junks' reflections and wakes
        c, q = math.cos(yaw), math.sin(yaw)
        u, v = ((X - x) * c + (Y - y) * q) / s, (-(X - x) * q + (Y - y) * c) / s
        sea.over(jade, 0.85 * sstep(1.0, 0.6, np.hypot(u / 9.5, v / 5.0)))
        sea.over('#4a3524', 0.55 * sstep(1.0, 0.5, np.hypot(u / 6.6, (v + 3.0 + 0.5 * rip) / 5.0)))
        sea.over('#e4efe9', 0.42 * sstep(1.0, 0.4, np.abs(v) / (1.1 + 0.16 * np.clip(-u - 6, 0, 30))) * sstep(-26, -9, u) * sstep(-6, -8.5, u) * np.clip(0.5 + 0.8 * L.noise(2.5, 3, 30), 0, 1))
    tex = {}
    parts = kr.rock_mesh(L, nvert=1900 if n < 700 else 2300, step=6.0)
    f.finish(parts, tex, NAME)
    parts.append(sea.part(tex, NAME + '.dds', z=1.4))
    F.finish(parts, tex)
    return kr.fake_sea(parts, tex) if n < 700 else (parts, tex)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
