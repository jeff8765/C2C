# -*- coding: utf-8 -*-
"""Matterhorn: the lone four-faced horn with its crooked tip above its glaciers (sculpted, see sculpt.py)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403

NAME = 'hz_nw_matterhorn'
TERRAINS = ['tundra', 'taiga', 'permafrost', 'jagged', 'rocky']


def build(n=768):
    L = Land(n, 180, 11)
    X, Y = L.X, L.Y
    # ---- the horn: four faces between sharp ridges; the plan is warped so that the ridges snake
    wx, wy = warp(X, Y, 7.0, 1 / 30.0, 3, 5)
    x, y = wx + 1.0, wy - 10.0
    lean = sstep(46, 0, np.hypot(x, y))
    x, y = x + 8.0 * lean ** 2.2, y - 3.0 * lean ** 2.2           # the tip hangs over to the west
    a = np.arctan2(y, x)
    d = (np.abs(x) ** 1.05 + np.abs(y) ** 1.05) ** (1 / 1.05) / np.sqrt(2)
    d = d * (1.0 - 0.16 * np.cos(a) + 0.07 * np.sin(2 * a + 0.6))
    t = np.clip(1 - d / 49.0, 0, 1)
    H = 104 * (0.86 * t ** 1.05 + 0.14 * t ** 3.0)
    H = H + 6 * np.exp(-((H - 52) / 9.0) ** 2) * sstep(0.55, 0.95, np.cos(a))      # the shoulder on the Hornli ridge
    H = H + sstep(4, 26, H) * (7.5 * (ridge(X, Y, 1 / 24.0, 6, 5) - 0.45) + 2.0 * fbm(X, Y, 1 / 6.0, 5, 8))
    # ---- the snow apron with rock spurs, and glacier basins between them
    spur = ridge(X, Y, 1 / 50.0, 6, 24)
    base = 27 * sstep(92, 20, L.R) ** 1.2 * (0.45 + 0.75 * spur ** 1.4)
    k = 7.0
    H = np.maximum(H, base) + np.maximum(k - np.abs(H - base), 0) ** 2 / (4 * k)
    H, L.flow = erode(H, L.dx, 80000, 4, ero=0.42, dep=0.25, wet=sstep(12, 34, H) * 0.95 + 0.05)
    q = H + 3.2 * fbm(X, Y, 1 / 30.0, 4, 31) + 0.10 * X          # tilted beds stand out as ledges
    f = q / 5.2 - np.floor(q / 5.2)
    H = H + sstep(20, 34, H) * 1.7 * (sstep(0.25, 0.75, f) - f) * (0.4 + 0.9 * np.clip(fbm(X, Y, 1 / 16.0, 3, 77) + 0.5, 0, 1))
    # ---- glaciers: smooth the basins
    N = normals(H, L.dx, 2.5)
    ice = sstep(38, 22, H + 6 * fbm(X, Y, 1 / 18.0, 4, 41)) * sstep(0.56, 0.74, N[..., 2] + 0.10 * fbm(X, Y, 1 / 9.0, 4, 42))
    crev = np.maximum(L.arcs(0, 10, 2.6, 10, 0.20, cover=0.12), 0.8 * L.arcs(0, 10, 5.0, 18, 0.12, 7, cover=0.2))
    L.H = H * (1 - ice) + (L.blur(H, 3.2) + 0.8 * fbm(X, Y, 1 / 9.0, 4, 55)) * ice
    L.D = -0.30 * L.blur(crev, 0.5) * ice
    ins = L.outline(83, 0.16, 1 / 38.0)
    L.foot(ins, 24, top=6, low=-13, rise=0.9)
    # ---- colours
    P, N = L.pts()
    zz = q + 2.0 * fbm(X, Y, 1 / 6.0, 4, 61)
    rock = ramp(np.mod(zz / 23.0, 1.0), [(0, '#5d5148'), (0.22, '#776a5e'), (0.4, '#57493f'), (0.62, '#83776a'), (0.8, '#655a52'), (1, '#5d5148')])
    rock = tint(rock, 1 + 0.20 * L.photo('crag', 46) + 0.16 * L.photo('cliff', 34, 3))
    rock = tint(rock, 1 + 0.10 * np.clip(L.cavity(1.6) / 0.8, -1.4, 1))
    rock = lerp(rock, rock * np.array([1.18, 0.98, 0.80]), 0.55 * sstep(0.0, 0.6, fbm(X, Y, 1 / 14.0, 4, 66)))
    scree = tint('#8d857b', 1 + 0.22 * L.photo('pebble', 30, 5) + 0.10 * L.photo('crackle', 44, 9))
    col = lerp(rock, scree, sstep(26, 10, H) * sstep(0.58, 0.80, N[..., 2]))
    snow = np.maximum(L.snow(26, 18, (0.44, 0.60), 18, hollow=1.0), sstep(84, 98, H) * sstep(0.25, 0.42, N[..., 2]) * 0.92)
    white = tint(np.array([0.90, 0.93, 0.97]), 1 + 0.035 * L.photo('ice', 50, 2))
    col = lerp(col, white, snow)
    icec = lerp(white * 0.98, '#a9c4d8', 0.35 * sstep(-0.2, 0.7, fbm(X, Y, 1 / 11.0, 4, 71)) + 0.5 * L.blur(crev, 0.5))
    icec = lerp(icec, scree * 0.95, sstep(0.30, 0.62, ridge(X, Y, 1 / 26.0, 4, 73)) * sstep(18, 6, L.H) * 0.55)       # moraines
    col = lerp(col, icec, ice)
    edge = sstep(20, 2, ins + 6 * fbm(X, Y, 1 / 8.0, 4, 81))       # the outermost ground turns to scree and thin turf
    turf = tint('#6d6f4d', 1 + 0.22 * L.photo('moss', 40, 7))
    col = lerp(col, lerp(scree, turf, sstep(-0.1, 0.5, fbm(X, Y, 1 / 13.0, 4, 83)) * 0.6), edge * 0.7)
    return L.finish(NAME, col, nvert=2300, vweight=1 + 0.8 * sstep(40, 100, L.H), uvwarp=0.6,
                    ambient=0.52, ao_strength=0.8, shadow_strength=0.85)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
