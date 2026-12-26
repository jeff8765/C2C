# -*- coding: utf-8 -*-
"""Wunda, Umbriel: an old worn crater in sooty ground, and on its floor one ring of blinding white ice round a small peak."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import importlib          # noqa: E402
import k_space            # noqa: E402
ks = importlib.reload(k_space)        # the pool may still hold an older one in memory

NAME = 'hz_nw_wunda'
TERRAINS = ['umbriel']
R = 44.0


def build(n=768):
    L = Land(n, 180, 251)
    X, Y = L.X, L.Y
    cx, cy = 2.0, 2.0
    x, y = X - cx, Y - cy
    a, rr = np.arctan2(y, x), np.hypot(x, y)
    rim = R * (1 + 0.030 * np.cos(2 * a + 2.4) + 0.020 * np.cos(5 * a + 0.6)) + 2.6 * ks.scallop(L, a, 13, 3, 1) - 1.0
    r = rr * R / rim
    q = r / R
    Q = np.maximum(q, 1)
    # ---- a crater worn down by four billion years: rounded rim, slumped wall, a level floor
    crestz = 4.2 + 2.0 * ks.around(L, a, 7, 4, 2)
    rough = 1.3 * (L.ridges(13, 5, 3) - 0.45) + 0.5 * L.noise(6, 5, 4)
    wall = crestz - 14.5 * sstep(1.02, 0.66, q) + (1.3 * (ks.polar(L, a, r, 30, 13, 5, 5, 1) - 0.45) + 1.6 * (L.ridges(9, 5, 25) - 0.45)) * sstep(1.0, 0.9, q) * sstep(0.60, 0.75, q)
    # the inner bench where the wall has slipped, broken off in places
    si = 0.81 * R + 2.6 * ks.scallop(L, a, 8, 2, 6)
    wall = wall + 1.9 * sstep(2.0, -2.0, np.abs(r - si) - 1.0) * sstep(-0.1, 0.3, ks.around(L, a, 9, 2, 7))
    floor = -9.6 + 0.5 * L.noise(11, 5, 8) + 0.25 * L.noise(4, 4, 9)
    G = np.where(q < 1, smax(wall, floor, 2.5), crestz * Q ** -3.0 + 1.6 * (ks.polar(L, a, r, 26, 14, 5, 10, 1) - 0.42) * Q ** -2.4)
    G = G + rough * sstep(0.80, 1.1, q)
    # ---- the white ring: a low rampart of fresh ice, uneven in width, with bays, flecks and one thin place
    rs = np.hypot(x - 0.5, y + 0.3) / (1 + 0.07 * np.cos(2 * a - 0.7) + 0.08 * ks.around(L, a, 10, 4, 11))
    wd = 5.6 + 1.9 * ks.around(L, a, 8, 3, 12) - 1.4 * np.exp(-((np.mod(a - 2.5 + math.pi, 2 * math.pi) - math.pi) / 0.5) ** 2)
    e = np.abs(rs - 16.5 - 1.2 * ks.around(L, a, 6, 2, 13)) - wd + 1.9 * L.noise(6, 5, 14)
    ringm = sstep(1.9, -1.7, e + 0.7 * L.noise(2.6, 3, 26))
    dust = sstep(6.5, 0.2, e) * sstep(0.05, 0.45, L.noise(3.0, 4, 16) + 0.24 * sstep(7, 0, e))
    G = G + ringm * (0.9 + 0.35 * L.noise(7, 4, 17))
    pk = 5.6 - 0.95 * np.hypot((x - 0.2) * 0.9, (y - 0.2) * 1.1) + 2.0 * (L.ridges(5, 5, 18) - 0.45)
    G = np.maximum(G, np.where(rr < 9, -9.6 + pk, -99))
    # ---- older and younger craters around, some bitten into the rim
    for px, py, pr, d in ((-44, -23, 9.0, 0.30), (45, 33, 8.0, 0.32), (49, -26, 6.0, 0.38), (-53, 24, 6.6, 0.30), (-14, -53, 5.6, 0.38), (18, 55, 5.4, 0.35), (28, -46, 3.6, 0.42)):
        ks.crater(L, G, px, py, pr, d, 0.13, flat=0.25, seed=int(pr * 10 + px))
    G, _ = ks.pocks(L, G, 420, 0.55, 3.0, 1, 1.9, chance=lambda u, v: 0.9 if np.hypot(u - cx, v - cy) > R * 0.72 else 0.22, depth=0.40, rim=0.14)
    ins = L.outline(89, 0.14, 1 / 30.0)
    ks.seat(L, G, ins, 28, hi=10.6, top=3.0, low=-12, rise=0.26, curve=0.010, k=0.80)
    # ---- colours: soot, soot and one white ring
    soot = lerp('#7e7b79', '#a09c99', 0.5 + 0.9 * L.noise(20, 5, 20))
    soot = lerp(soot, '#6b6866', 0.5 * sstep(0.05, 0.5, L.noise(12, 5, 21)))
    soot = tint(soot, 1 + 0.16 * L.photo('crag', 38) + 0.10 * L.photo('fold', 58) + 0.05 * L.photo('pebble', 22))
    out = lerp('#b3aea8', '#dcd8d6', 0.5 + 1.1 * L.noise(13, 5, 22))
    out = lerp(out, ks.ground(L, 'umbriel'), 0.85)
    col = lerp(soot, out, sstep(46, 10, ins + 12 * L.noise(15, 5, 23)))
    col = lerp(col, '#5f5c5b', 0.72 * sstep(0.74, 0.60, q))                                              # the floor is the darkest ground
    col = lerp(col, '#aeaaa6', 0.45 * np.exp(-((q - 1.0) / 0.05) ** 2))
    white = tint(lerp('#ffffff', '#cfdde8', 0.5 + 0.9 * L.noise(6, 4, 24)), 1 + 0.045 * L.photo('ice', 44))
    col = lerp(col, white, np.clip(0.97 * ringm + 0.55 * dust * (1 - ringm), 0, 1))
    col = lerp(col, '#8b8784', 0.8 * sstep(-7.5, -5.5, G) * sstep(9, 7, rr))
    col = tint(col, 1 + 0.12 * np.clip(L.cavity(1.1) / 0.5, -1.4, 1))
    return L.finish(NAME, col, nvert=2400, ambient=0.40, ao_strength=0.75, ao_radius=14, elevation=30,
                    sky=(0.97, 0.99, 1.06), sun=(1.03, 1.0, 0.96), sun_soft=0.06)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
