# -*- coding: utf-8 -*-
"""Zhangjiajie (Wulingyuan): a forest of tall thin quartz-sandstone pillars, each a bundle of jointed blocks of unequal
height with pines on its tops and ledges, crowded in groups over a deep green gorge, with veils of mist between them."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import trees_v2           # noqa: E402
import importlib          # noqa: E402
import k_rock             # noqa: E402
kr = importlib.reload(k_rock)       # an older pool keeps helper modules in memory

NAME = 'hz_nw_zhangjiajie'
TERRAINS = ['lush', 'grassland', 'muddy']
# x, y, half axes, turn (degrees), height of the top
PILLARS = [
    (-34, 52, 8.0, 5.2, 18, 101), (-22, 46, 4.8, 4.2, 5, 110), (-47, 44, 5.8, 5.0, -12, 90), (-59, 35, 4.4, 4.0, 15, 73), (-37, 33, 5.0, 4.4, 0, 84), (-25, 31, 3.9, 3.5, 22, 69),
    (3, 60, 6.2, 5.0, 10, 96), (14, 54, 4.4, 4.0, -12, 106), (31, 53, 8.2, 5.2, -16, 95), (45, 45, 5.0, 4.4, 12, 84), (22, 38, 4.2, 3.8, 5, 77), (58, 33, 5.2, 4.4, 18, 66), (38, 31, 4.8, 4.2, -5, 73),
    (-6, 26, 6.0, 4.8, 9, 88), (3, 12, 4.2, 3.7, 0, 65), (-15, 9, 4.5, 3.9, 12, 63), (18, 21, 3.9, 3.5, 4, 61),
    (-54, 13, 6.8, 4.6, 16, 61), (-42, 5, 4.7, 4.1, 0, 68), (-65, -4, 4.2, 3.7, 10, 43), (-30, 13, 4.0, 3.6, 15, 57), (-27, -7, 4.3, 3.8, 6, 47),
    (52, 8, 6.0, 4.6, -10, 58), (40, 3, 4.3, 3.9, 12, 65), (66, 13, 3.9, 3.5, 0, 47), (28, -3, 4.1, 3.6, 5, 50), (17, -10, 4.2, 3.7, 10, 54),
    (-36, -24, 5.8, 4.5, 14, 48), (-48, -29, 4.1, 3.7, 0, 35), (-19, -23, 4.0, 3.6, 8, 40), (-28, -42, 3.7, 3.3, 5, 28),
    (36, -28, 5.1, 4.3, -6, 42), (48, -23, 3.9, 3.5, 12, 34), (20, -41, 3.9, 3.5, 10, 29), (6, -29, 3.6, 3.2, 0, 31), (61, -20, 3.4, 3.1, 0, 24)]
PILLARS = [(0.92 * x, 0.90 * y + 1.0, a, b, t, h) for x, y, a, b, t, h in PILLARS]


def gorge(X, Y):
    """distance from the bottom of the gorge that winds from the front between the groups to the back"""
    return X - (-3 + 12 * np.sin((Y + 2) / 27.0))


def build(n=768):
    L = Land(n, 180, 221)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 6.0, 1 / 30.0, 3, 4)
    g = np.abs(gorge(wx, wy))
    hill = np.zeros(X.shape)
    for x, y, a, b, turn, top in PILLARS:                                            # wooded shoulders under every group
        hill = hill + (0.45 + top / 160.0) * np.exp(-(np.hypot(wx - x, wy - y) / 15.0) ** 2)
    H = 3.0 + 14 * np.clip(hill, 0, 2.4) ** 0.8 * (0.25 + 0.75 * sstep(1, 14, g)) * (0.62 + 0.38 * sstep(-50, 40, Y))
    H = H + sstep(5, 12, H) * 4.0 * (L.ridges(26, 4, 2) - 0.45) + 0.8 * L.noise(8, 4, 3)
    H, L.flow = erode(H, L.dx, 40000, 4, ero=0.25, dep=0.35)
    L.H = H
    ins = L.outline(88, 0.15, 1 / 34.0)
    L.foot(ins, 21, top=4.5, low=-12, rise=0.7)
    ground = L.H.copy()
    # ---- the pillars: a tall block and one to three lower slabs that lean on it
    vx = X + 0.9 * L.noise(6.0, 3, 41) + 0.45 * L.noise(2.2, 3, 42)
    vy = Y + 0.9 * L.noise(6.0, 3, 43) + 0.45 * L.noise(2.2, 3, 44)
    P, crown = ground.copy(), np.zeros(X.shape, bool)
    for i, (x, y, a, b, turn, top) in enumerate(PILLARS):
        rng = np.random.default_rng(60 + i)
        base = kr.at(L, x, y) - 4.0
        blocks = [(x, y, a, b, turn, top)]
        for j in range(int(rng.integers(1, 4))):
            q = rng.uniform(0, 2 * math.pi)
            blocks.append((x + 0.62 * a * math.cos(q), y + 0.62 * b * math.sin(q), a * rng.uniform(0.45, 0.72), b * rng.uniform(0.50, 0.75), turn + rng.uniform(-25, 25), base + (top - base) * rng.uniform(0.60, 0.95)))
        for j, (x_, y_, a_, b_, t_, h_) in enumerate(blocks):
            w, T = kr.block(L, P, x_, y_, a_, b_, t_, h_, 1000 + 10 * i + j, base=base, steep=(18.0, 45.0), tilt=0.22, wx=vx, wy=vy)
            crown[w] |= (T > h_ - 1.3) & (T >= P[w] - 1e-6)
    crown &= P > ground + 8
    rise = P - ground
    L.alpha = np.maximum(L.alpha, sstep(4.0, 1.5, ndi.distance_transform_edt(rise < 0.5) * L.dx))              # no pillar stands in the fading rim
    L.H = P + 0.7 * L.noise(2.6, 3, 45) * crown
    # ---- colours of the ground: forest, a few bare rocks
    N = normals(ground, L.dx, 0.9)
    under = tint(lerp('#4f642c', '#6f7a3b', 0.5 + 0.9 * L.noise(12, 4, 4)), 1 + 0.20 * L.photo('lush', 30) + 0.14 * L.photo('moss', 24))
    crag = tint(lerp('#b89c80', '#9a8d7e', 0.5 + L.noise(9, 4, 5)), 1 + 0.24 * L.photo('crag', 26) + 0.12 * L.photo('cliff', 22))
    col = lerp(under, crag, 0.8 * sstep(0.60, 0.42, N[..., 2] + 0.12 * L.noise(5, 4, 6)))
    wood = sstep(-0.62, -0.25, L.noise(13, 4, 8) + 0.25) * sstep(3, 16, ins + 5 * L.noise(6, 4, 9)) * (rise < 0.5)
    tc, cov = L.trees(0.96 * wood, 2.3, 1.62, 1.9, dark='#2c4c21', light='#739744')
    tc = tint(tc, 1 + 0.30 * L.noise(1.1, 3, 22) + 0.20 * L.noise(9, 3, 23))
    col = lerp(col, tc, 0.96 * cov)
    # ---- sandstone, bushes and pines as the camera sees them
    light = dict(ambient=0.53, ao_strength=0.70, ao_radius=18, sun=(1.06, 1.0, 0.90), sky=(0.88, 0.98, 1.12))
    f = kr.Front(L, L.alpha > 0.994, light, wall=0.60, cap=1.22)
    z, nz = f.P[..., 2], f.N[..., 2]
    wall_ = sstep(0.62, 0.35, nz)
    zz = z + 60 + 0.7 * f.noise3(24, 2, 1) + 0.02 * f.P[..., 0]
    v, k, t = kr.beds(zz, 6.4, 7, 0.95)
    v2, k2, _ = kr.beds(zz + 0.3 * f.noise3(5, 2, 2), 2.0, 9, 0.95, 128)
    tone, fine = kr.dice(64, 11)[k], kr.dice(128, 12)[k2]
    c = lerp('#f2d5b2', '#dcb08a', 0.5 + 0.9 * f.noise3(14, 3, 3))
    c = lerp(c, '#c9c3b8', 0.75 * sstep(-0.05, 0.40, f.noise3(9, 3, 4, 0, 0.4)))                               # grey weathered faces
    c = lerp(c, '#e39c69', 0.55 * sstep(0.10, 0.50, f.noise3(8, 3, 5)))                                        # rusty fresh ones
    c = tint(c, 0.88 + 0.14 * tone + 0.12 * fine)
    patchy = sstep(-0.40, 0.25, f.noise3(7, 3, 6))
    seam = np.maximum(sstep(0.76, 1.0, np.abs(v)), 0.5 * sstep(0.6, 1.0, np.abs(v2)) * (fine > 0.45)) * patchy
    c = lerp(c, '#6b4c3a', 0.50 * seam * wall_)
    c = lerp(c, '#5d534b', 0.46 * sstep(0.10, 0.50, f.noise3(4.2, 4, 7, 0, 0.10)) * wall_)                       # water stains
    c = lerp(c, '#57453a', 0.55 * sstep(0.72, 0.93, f.noise3(8, 3, 8, 1, 0.08)) * wall_)                         # joints
    c = tint(c, 1 + 0.18 * f.photo('cliff', 22) + 0.14 * f.photo('crag', 24))
    c = tint(c, 1 - 0.34 * sstep(0.28, 0.50, nz) * sstep(0.97, 0.80, nz))                                       # the rim of a top faces the sun: no white line
    tc, cov = f.crowns(1.9, 1.32, 21, '#1a351a', '#6c9445')
    moss = lerp('#24401c', '#46662c', 0.5 + 0.9 * f.noise3(3.0, 3, 17))
    q = (nz - 0.36) + 0.62 * f.noise3(8, 4, 9, 0, 0.8) + 0.42 * sstep(0.55, 1.0, np.abs(v)) * sstep(-0.05, 0.35, f.noise3(6, 3, 10))
    green = sstep(0.0, 0.10, q)
    c = lerp(c, lerp(moss, tc, cov), 0.97 * green)
    rockm = sstep(0.4, 1.8, z - f.see(ground) + 0.8 * f.noise3(4, 3, 18))
    F = trees_v2.Foliage(NAME, ['conifer', 'jungle', 'conifer', 'leafy'], seed=31, bark='#5a4636', palettes={0: ('#1b3820', '#6f994e', '#3a2d22'), 2: ('#203c1e', '#7fa552', '#3a2d22'), 3: ('#26421c', '#86a84a', '#4a3a28')})
    rng = np.random.default_rng(9)
    spots = []
    w = (green * sstep(0.62, 0.80, nz) * rockm * (z > f.see(ground) + 9)).ravel()
    cum = np.cumsum(w)
    for _ in range(6000):
        if len(spots) >= 84:
            break
        m = int(np.searchsorted(cum, rng.random() * cum[-1]))
        p = f.P[m // f.tex, m % f.tex]
        if any(((p - o) ** 2).sum() < 9.5 for o in spots):
            continue
        spots.append(p)
        h = rng.uniform(4.4, 7.4)
        F.conifer(p[0], p[1], p[2] - 0.5, h, 0.38 * h, layers=3, which=int(rng.choice([0, 2])), start=0.25, tone=rng.uniform(0.95, 1.2))
    # ---- mist lies in the gorge; it is part of the picture, so no card cuts through the pillars
    fog = 0.95 * f.veil(-4, 52, 58, 16, 1) * sstep(58, 30, z) + 0.75 * f.veil(6, 21, 40, 11, 2) * sstep(36, 16, z) + 0.45 * f.veil(40, 8, 24, 8, 3) * sstep(30, 14, z) + 0.40 * f.veil(-44, 12, 22, 7, 4) * sstep(34, 16, z)
    f.paint(lerp(f.see(col), c, rockm), sharpen=0.5, over=('#e6eef0', np.clip(fog, 0, 0.88)))
    with kr.rims(L, [crown, rise > 2.5], step=4.2):
        parts, tex = L.finish(NAME, col, nvert=2300, vweight=1 + 0.8 * (rise > 2), fit_sigma=0.35)
    f.finish(parts, tex, NAME)
    F.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
