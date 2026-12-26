# -*- coding: utf-8 -*-
"""Shackleton, the Moon's south pole: a perfect bowl full of night, one thin crescent of its rim burning in level sunlight."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import importlib          # noqa: E402
import k_space            # noqa: E402
ks = importlib.reload(k_space)        # the pool may still hold an older one in memory

NAME = 'hz_nw_shackleton'
TERRAINS = ['lunar_highland', 'lunar_regolith']
R = 39.0


def build(n=768):
    L = Land(n, 180, 223)
    X, Y = L.X, L.Y
    cx, cy = 1.0, 4.0
    x, y = X - cx, Y - cy
    a, rr = np.arctan2(y, x), np.hypot(x, y)
    r = rr / (1 + 0.012 * np.cos(3 * a + 1.0) + 0.020 * ks.around(L, a, 12, 4, 1))                    # as round as craters get
    # ---- relief for the light, 0 = the plain
    crestz = 4.6 + 1.5 * ks.around(L, a, 10, 4, 2) + 0.7 * ks.around(L, a, 40, 3, 3)
    q = np.clip(r / R, 0, None)
    chute = ks.polar(L, a, r, 80, 40, 4, 4, 1) - 0.45                                                # avalanche chutes down the wall
    bowl = crestz - 31.0 * (1 - np.clip(q, 0, 1) ** 1.9) + 1.3 * chute * sstep(1.0, 0.9, q) * sstep(0.25, 0.5, q)
    bowl = smax(bowl, np.full(X.shape, -24.0) + 1.0 * L.noise(9, 4, 5), 4.0)
    hills = 5.0 * (L.ridges(46, 5, 6) - 0.45) + 1.0 * L.noise(14, 5, 7)
    out = crestz * np.maximum(q, 1) ** -3.6 + hills * sstep(1.05, 1.6, q) + 1.5 * (ks.polar(L, a, r, 46, 20, 5, 8, 1) - 0.4) * np.maximum(q, 1) ** -2.5
    G = np.where(r < R, bowl, out)
    for px, py, pr in ((-46, -27, 8.5), (44, -31, 6.0), (17, -44, 5.0), (-24, -45, 3.6), (57, 13, 5.4), (-58, 22, 5.2), (39, 40, 6.5), (-28, 47, 4.4)):
        ks.crater(L, G, px, py, pr, 0.42, 0.17, seed=int(pr * 10))
    G, _ = ks.pocks(L, G, 420, 0.6, 3.4, 1, 1.8, chance=lambda u, v: 0.9 if np.hypot(u - cx, v - cy) > R * 1.12 else 0.10, depth=0.42, rim=0.15)
    for ang, pr, dd in ((-103, 2.6, 0.4), (-52, 2.0, -0.6), (152, 2.4, 0.2), (30, 1.8, 0.3), (-150, 1.8, -0.4)):          # small craters on the crest itself
        q_ = math.radians(ang)
        ks.crater(L, G, cx + (R + dd) * math.cos(q_), cy + (R + dd) * math.sin(q_), pr, 0.42, 0.15, erase=0.5, seed=ang + 200)
    ins = L.outline(89, 0.12, 1 / 30.0)
    ks.seat(L, G, ins, 27, hi=12.8, top=3.0, low=-12, rise=0.32, curve=0.012, k=0.43)
    # ---- two suns: level light for the pit (only the far crest catches it), a low one for the ground outside
    kit = L.light

    def polar_day(HD, **kw):
        far = kit(HD, elevation=19, ambient=0.16, ao_strength=0.7, shadow_strength=0.95, sun_soft=0.03, sky=(0.95, 0.99, 1.08), sun=(1.02, 1.0, 0.97), bounce=0.02)
        pit = kit(HD, elevation=3.7, ambient=0.010, ao_strength=0.9, shadow_strength=1.0, sun_soft=0.012, sky=(0.7, 0.9, 1.3), sun=(1.06, 1.0, 0.90), bounce=0.0)
        m = sstep(R + 0.6, R - 1.2, r)[..., None]
        glim = (0.20 * np.exp(-np.clip(4.0 - G, 0, None) / 6.5))[..., None] * np.array([0.72, 0.92, 1.25])         # light thrown back from the burning crest
        return far * (1 - m) + np.minimum(pit * 0.62 + far * glim, 1.9) * m
    L.light = polar_day
    # ---- colours
    grain = 1 + 0.17 * L.photo('crag', 38) + 0.10 * L.photo('fold', 56) + 0.05 * L.photo('pebble', 22)
    col = lerp('#73736f', '#8a8987', 0.5 + 0.9 * L.noise(22, 5, 12))
    col = lerp(col, '#b3b0a8', 0.75 * np.exp(-((r - R) / 3.2) ** 2))
    col = lerp(col, '#7a7a7c', 0.8 * sstep(30, 8, ins))
    col = lerp(col, '#e8e2d6', 0.8 * sstep(R + 0.3, R - 1.0, r) * sstep(-13, 2, G))
    col = tint(col, grain)
    col = tint(col, 1 + 0.10 * np.clip(L.cavity(1.0) / 0.5, -1.4, 1))
    # ice that no sun has ever touched: a breath of blue, deep down
    ice = sstep(-0.05, 0.55, L.noise(13, 4, 13) + 0.18 * L.photo('frost', 30)) * sstep(-17.5, -23.5, G) * (r < R)
    em = (0.115 * ice)[..., None] * np.array([0.52, 0.80, 1.10]) + (0.022 * sstep(-6, -22, G) * (r < R))[..., None] * np.array([0.5, 0.8, 1.3])
    return L.finish(NAME, col, nvert=2300, vweight=1 + 0.6 * (r < R * 1.12), emissive=em, flat_rim=0.7)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
