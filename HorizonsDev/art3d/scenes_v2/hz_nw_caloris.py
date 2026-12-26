# -*- coding: utf-8 -*-
"""Caloris, Mercury: orange lava plains inside a ring of broken mountains, cracked from the middle like a spider's web."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import importlib          # noqa: E402
import k_space            # noqa: E402
ks = importlib.reload(k_space)        # the pool may still hold an older one in memory

NAME = 'hz_nw_caloris'
TERRAINS = ['mercury']
SPIDER = (3.0, 2.0)
RR = 54.0
# younger craters: x, y, radius, kind (dark or bright halo)
HALO = [(-29, -18, 4.6, 'dark'), (-33, 12, 3.2, 'dark'), (22, -31, 3.6, 'bright'), (-11, 34, 3.0, 'bright'), (33, 21, 4.2, 'dark'), (38, -10, 2.5, 'bright')]


def build(n=768):
    L = Land(n, 180, 231)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y - 2.0, 7.0, 1 / 30.0, 5, 4)
    a = np.arctan2(wy, wx)
    r = np.hypot(wx, wy * 1.03) / (1 + 0.05 * ks.around(L, a, 8, 3, 1))
    # ---- the plains inside: smooth, gently buckled, a few low wrinkle ridges
    G = -2.0 + 0.9 * L.noise(30, 4, 2) + 0.4 * L.noise(7, 5, 3)
    f1, f2, cid = cells(X + 7 * L.noise(24, 4, 4), Y + 7 * L.noise(24, 4, 5), 1 / 24.0, 6, 0.95)
    e = (f2 - f1) * 24.0 + 0.8 * L.noise(5, 3, 7)
    G = G + 0.6 * np.exp(-(e / 0.9) ** 2) * sstep(0.05, 0.40, L.noise(15, 3, 8)) * sstep(20, 28, r)
    G = G + 1.6 * np.clip(1 - np.abs(r - 39.0 - 2.0 * L.noise(14, 4, 9)) / 2.0, 0, 1) * sstep(-0.05, 0.35, ks.around(L, a, 15, 3, 10)) * (0.4 + L.ridges(5, 4, 11))
    # ---- the ring: ranges and single massifs, gaps between them, steep towards the basin; a lower ring outside
    crag = 0.62 * L.ridges(13, 6, 16) + 0.38 * L.ridges(6, 5, 17)
    c1, c2, ci = cells(wx, wy, 1 / 17.0, 14, 1.0)
    lump = 0.35 + 0.65 * sstep(0.02, 0.30, c2 - c1)
    ringm = np.where(r < RR, sstep(RR - 5.0, RR + 0.5, r), np.exp(-(np.maximum(r - RR, 0) / 8.5) ** 2))
    present = sstep(-0.42, 0.02, ks.around(L, a, 13, 4, 15))
    mts = ringm * present * lump * (3.5 + 15.0 * np.clip(crag - 0.16, 0, 1) ** 1.05) * (0.75 + 0.5 * ci)
    outer = np.exp(-((r - RR - 18.0) / 4.5) ** 2) * sstep(-0.1, 0.3, ks.around(L, a, 12, 3, 24)) * 9.0 * np.clip(crag - 0.18, 0, 1)
    ground = -0.6 + 1.2 * L.noise(16, 5, 18) + 1.6 * (ks.polar(L, a, r, 34, 26, 5, 19, 1) - 0.42) + 1.2 * (L.ridges(9, 5, 20) - 0.42)
    bay = np.clip(L.noise(13, 4, 21) + 0.05, 0, 1)
    edge = sstep(RR + 4.0 + 19 * bay, RR - 1.5, r)                                                  # lava spilled out through the gaps
    G = G * edge + ground * (1 - edge) + mts + outer
    # ---- Pantheon Fossae: narrow cracks run out from the middle, no two alike
    sx, sy = X - SPIDER[0], Y - SPIDER[1]
    rng = np.random.default_rng(78)
    web = np.zeros(X.shape)
    k = 84
    for i in range(k):
        q = 2 * math.pi * (i + 1.1 * (rng.random() - 0.5)) / k
        ln = (5 + 21 * rng.random() ** 1.6) * (0.80 + 0.35 * math.sin(2 * q + 0.9))                # more of them west and east
        st = 2.5 + 17 * rng.random() ** 1.4
        u, v = sx * math.cos(q) + sy * math.sin(q), -sx * math.sin(q) + sy * math.cos(q)
        t = (u - st) / ln
        v = v - (rng.random() - 0.5) * 7 * np.clip(t, 0, 1.2) ** 2 + 0.9 * fbm(u, u * 0, 1 / 8.0, 3, 300 + i) + 0.25 * L.noise(3.0, 2, 400 + i)
        w = (0.66 - 0.30 * np.clip(t, 0, 1)) * (0.6 + 0.7 * rng.random())
        web = np.maximum(web, sstep(w, w * 0.35, np.abs(v)) * sstep(0, 0.08, t) * sstep(1.0, 0.80, t) * (0.45 + 0.55 * rng.random()))
    G = G - 0.72 * web
    # ---- craters
    G, _ = ks.pocks(L, G, 280, 0.5, 2.2, 1, 2.1, chance=lambda u, v: 0.45 if np.hypot(u, v) < 52 else 0.95, depth=0.60, rim=0.18)
    ks.crater(L, G, SPIDER[0] + 0.8, SPIDER[1] - 1.2, 2.7, 0.80, 0.24, flat=0.3, seed=5)                          # Apollodorus
    hb, hd, pits = np.zeros(X.shape), np.zeros(X.shape), np.zeros(X.shape)
    for px, py, pr, kind in HALO:
        ks.crater(L, G, px, py, pr, 0.80, 0.24, flat=0.35, wob=0.12, seed=int(px + 90))
        c = np.hypot(X - px, Y - py) / pr * (1 + 0.16 * L.noise(6, 3, 50))
        m = hb if kind == 'bright' else hd
        q = np.arctan2(Y - py, X - px)
        spray = 0.5 + 0.9 * fbm(np.cos(q) * 2.4 + px, np.sin(q) * 2.4 + py, 1.0, 3, 51)
        m[:] = np.maximum(m, sstep(0.8, 1.0, c) * sstep(3.8 if kind == 'bright' else 2.3, 1.05, c + 1.2 * (0.6 - spray)))
        pits[:] = np.maximum(pits, sstep(1.0, 0.7, c) * (1.0 if kind == 'bright' else 0.0))
    ins = L.outline(89, 0.14, 1 / 28.0)
    ks.seat(L, G, ins, 27, hi=6.4, top=3.0, low=-12, rise=0.20, curve=0.010, k=0.85)
    # ---- colours
    pl = lerp('#d6a87c', '#efd6b2', 0.5 + 0.9 * L.noise(24, 5, 30))
    pl = lerp(pl, '#c08d67', 0.60 * sstep(0.05, 0.5, L.noise(14, 5, 31)))
    pl = lerp(pl, '#b9aaa6', 0.60 * sstep(RR - 17, RR - 2, r + 7 * L.noise(12, 4, 32)))                   # the older floor shows near the ring
    pl = tint(pl, 1 + 0.10 * L.photo('plain', 44) + 0.09 * L.photo('fold', 58) + 0.06 * L.photo('pebble', 22))
    out = lerp('#acaabd', '#c2bfd5', 0.5 + 0.9 * L.noise(15, 5, 33))
    out = tint(out, 1 + 0.12 * L.photo('crag', 36) + 0.08 * L.photo('plain', 40))
    out = lerp(out, ks.ground(L, 'mercury'), sstep(40, 12, ins))
    rock = lerp('#aba3a8', '#d9cdc5', 0.5 + 0.9 * L.noise(7, 4, 34))
    rock = tint(rock, 1 + 0.20 * L.photo('crag', 30) + 0.12 * L.photo('cliff', 24, 2))
    col = lerp(out, pl, edge)
    mt = sstep(0.8, 3.0, mts + outer)
    col = lerp(col, rock, mt)
    col = lerp(col, '#a07352', 0.42 * web * edge)
    col = lerp(col, '#f8f4ea', 0.88 * hb)
    col = lerp(col, '#6a534b', 0.72 * hd)
    col = lerp(col, '#f3ecdd', 0.6 * pits)
    col = tint(col, 1 + 0.13 * np.clip(L.cavity(1.1) / 0.5, -1.4, 1))
    return L.finish(NAME, col, nvert=2800, vweight=1 + 0.8 * mt, ambient=0.56, ao_strength=0.55, ao_radius=12, elevation=33,
                    sky=(0.98, 0.98, 1.06), sun=(1.05, 1.0, 0.92), sun_soft=0.05)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
