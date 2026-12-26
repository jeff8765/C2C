# -*- coding: utf-8 -*-
"""Valhalla, Callisto: a pale frozen splash, and ripple after broken ripple running out from it over dark, frost-speckled ice."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import importlib          # noqa: E402
import k_space            # noqa: E402
ks = importlib.reload(k_space)        # the pool may still hold an older one in memory

NAME = 'hz_nw_valhalla'
TERRAINS = ['callisto']
# ripples: radius, wander, height, width of the long inner slope and of the scarp outside, share of the circle it covers
RINGS = [(19.5, 1.4, 1.0, 3.2, 0.7, 0.62), (23.6, 1.8, 1.5, 4.0, 0.8, 0.70), (27.0, 1.5, 0.9, 2.6, 0.6, 0.42), (30.8, 2.0, 1.7, 4.4, 0.8, 0.66),
         (34.2, 1.6, 1.0, 2.8, 0.6, 0.40), (38.4, 2.2, 1.8, 4.8, 0.9, 0.62), (41.6, 1.6, 0.9, 2.4, 0.6, 0.34), (46.2, 2.4, 1.8, 5.0, 0.9, 0.58),
         (50.0, 1.8, 1.1, 3.0, 0.7, 0.38), (55.2, 2.6, 1.8, 5.4, 1.0, 0.54), (59.4, 2.0, 1.1, 3.2, 0.7, 0.36), (65.2, 2.8, 1.7, 5.6, 1.0, 0.48),
         (71.0, 2.4, 1.2, 4.4, 0.9, 0.36), (78.0, 3.0, 1.3, 5.6, 1.0, 0.36)]


def build(n=768):
    L = Land(n, 180, 241)
    X, Y = L.X, L.Y
    cx, cy = -5.0, 3.0
    wx, wy = warp(X - cx, Y - cy, 4.5, 1 / 34.0, 5, 3)
    a = np.arctan2(wy, wx)
    r = np.hypot(wx * 0.97, wy * 1.04) * (1 + 0.03 * np.cos(2 * a + 0.8))
    # ---- ripples: leaning ridges, steep outside, each one a chain of arcs that start, fork, run double and die
    G = 0.7 * L.noise(22, 5, 1) + 0.5 * (L.ridges(9, 5, 2) - 0.45) + 0.25 * L.noise(4, 4, 3)
    ice = np.zeros(X.shape)
    for i, (R, wan, h, wi, wo, cover) in enumerate(RINGS):
        d = r - R - 1.2 * wan * ks.around(L, a, 9 + 2 * i, 4, 30 + i) - 0.6 * L.noise(6, 4, 60 + i)
        on = 0.5 + 1.1 * fbm(np.cos(a) * (1.6 + 0.16 * i) + i * 3.3, np.sin(a) * (1.6 + 0.16 * i) - i * 1.9, 1.0, 3, 90 + i)      # 0..1 along the circle
        on = sstep(1 - cover - 0.12, 1 - cover + 0.25, on + 0.12 * L.noise(7, 3, 120 + i))
        p = np.where(d < 0, np.clip(1 + d / wi, 0, 1) ** 1.6, np.clip(1 - d / wo, 0, 1))
        G = G + h * p * on * (0.75 + 0.5 * L.ridges(5, 4, 150 + i))
        G = G - 0.35 * h * on * np.exp(-((d - wo - 0.9) / 0.9) ** 2)                                 # the trough at the foot of the scarp
        ice = np.maximum(ice, on * sstep(-1.7, -0.2, d) * sstep(wo + 0.5, 0.2, d) * (0.55 + 0.25 * h))
    fine = L.arcs(cx, cy, 2.4, 11, 0.26, 4, cover=0.05) * sstep(18, 24, r)                               # finer ripples between them
    G = G - 0.45 * fine
    # ---- the splash in the middle: smooth, with a frayed shore
    rc = r + 9.0 * L.noise(15, 5, 6) + 4.5 * L.noise(5, 4, 7)
    core = sstep(29.0, 10.0, rc)
    G = G * (1 - 0.55 * core) + core * (0.6 + 0.45 * L.noise(7, 5, 8) + 0.5 * (L.ridges(9, 5, 16) - 0.45))
    halo = np.exp(-np.maximum(rc - 14, 0) / 11.0)
    # ---- frost-rimmed craters everywhere, hardly any in the young middle
    mark, bowl = np.zeros(X.shape), np.zeros(X.shape)
    G, lst = ks.pocks(L, G, 560, 0.5, 2.8, 1, 1.9, chance=lambda u, v: 0.85 if np.hypot(u - cx, v - cy) > 20 else 0.12, mark=mark, inner=bowl, depth=0.42, rim=0.17)
    ins = L.outline(89, 0.16, 1 / 27.0)
    ks.seat(L, G, ins, 30, hi=6.2, top=3.0, low=-12, rise=0.16, curve=0.006, k=0.85)
    # ---- colours: dark dust over ice, ice showing on every crest
    dark = lerp('#5a5a5e', '#7d7d80', 0.5 + 0.9 * L.noise(18, 5, 9))
    dark = lerp(dark, '#6a5d50', 0.5 * sstep(0.0, 0.5, L.noise(26, 4, 10)))
    dark = tint(dark, 1 + 0.17 * L.photo('crag', 36) + 0.10 * L.photo('fold', 54) + 0.05 * L.photo('pebble', 22))
    pale = lerp('#fbf8ec', '#dfe4e2', 0.5 + 0.9 * L.noise(9, 4, 11))
    pale = tint(pale, 1 + 0.09 * L.photo('ice', 40) + 0.06 * L.photo('frost', 30))
    far = ks.ground(L, 'callisto')
    col = lerp(dark, far, sstep(56, 12, ins + 16 * L.noise(18, 5, 13)))
    col = lerp(col, '#a9a89f', 0.75 * halo * (1 - core))
    col = lerp(col, pale, np.clip(1.25 * ice * (0.80 + 0.9 * L.noise(6, 4, 14)), 0, 0.95))
    col = lerp(col, pale, 0.97 * core)
    sp = np.clip(mark * sstep(0.62, 0.95, mark + 0.18 * L.noise(3.5, 3, 15)), 0, 1)
    col = lerp(col, '#f1f3f0', 0.85 * sp * sstep(24, 30, r))
    col = lerp(col, '#8c9196', 0.5 * bowl * sstep(24, 30, r))
    col = tint(col, 1 + 0.13 * np.clip(L.cavity(1.1) / 0.5, -1.4, 1))
    return L.finish(NAME, col, nvert=2300, ambient=0.46, ao_strength=0.6, ao_radius=8, elevation=32,
                    sky=(0.95, 0.99, 1.08), sun=(1.03, 1.0, 0.95), sun_soft=0.06)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
