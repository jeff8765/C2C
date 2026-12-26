# -*- coding: utf-8 -*-
"""Sossusvlei: knife-crested red star dunes round a white clay pan with its dead camel-thorn trees."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import trees_v2           # noqa: E402

NAME = 'hz_nw_sossusvlei'
TERRAINS = ['dunes', 'desert']
TREES = [(-15, -26, 9), (-4, -31, 11), (9, -25, 9.5), (18, -33, 8.5), (-11, -38, 8), (4, -40, 10), (-23, -32, 7.5), (23, -28, 7.5)]
# crest line, crest heights, slope left and right of the line; crests run north-south: east face in the sun, west in shade
DUNES = [([(14, -4), (0, 9), (14, 26), (0, 45), (10, 62), (2, 84)], [13, 27, 36, 41, 31, 5], 0.78, 0.56),
         ([(9, 32), (32, 44), (60, 38)], [37, 17, 2], 0.62, 0.62),
         ([(-50, -34), (-44, -14), (-55, 4), (-48, 26)], [3, 17, 17, 6], 0.78, 0.56), ([(56, -34), (49, -16), (60, 2), (56, 18)], [3, 15, 13, 4], 0.78, 0.56)]


def build(n=768):
    L = Land(n, 180, 88)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 2.2, 1 / 26.0, 5, 3)
    H = np.full(X.shape, -4.0)
    q = np.linspace(0, 1, 46)
    for pts, h, lf, rt in DUNES:
        H = np.maximum(H, crest(wx, wy, smooth_line(pts, 46), np.interp(q, np.linspace(0, 1, len(h)), h), lf, rt, 0.0009))
    H = smax(H, 2.8 * sstep(90, 50, L.R) + 0.9 * L.noise(20, 4, 3), 3.0)
    pan = np.hypot((X - 1) / 33.0, (Y + 31) / 16.0) + 0.17 * L.noise(17, 4, 1)
    H = smin(H, 2.4 + 1.9 * np.maximum((pan - 1.0) * 23, 0), 1.5)                       # the dunes run down to the pan
    panm = sstep(1.08, 0.97, pan)
    H = H * (1 - panm) + (2.0 + 0.25 * L.noise(6, 3, 2)) * panm
    L.H = thermal(H, L.dx, 45.0, 6)
    # wind ripples; mud cracks in the pan
    rp = np.sin((X * 0.5 + Y) * 1.9 + 3.0 * L.noise(14, 3, 4)) * 0.09 + np.sin((X * 0.8 - Y * 0.5) * 0.62 + 2.5 * L.noise(26, 3, 5)) * 0.16
    c1, c2, _ = cells(X, Y, 1 / 2.6, 31)
    crack = sstep(0.09, 0.02, c2 - c1) * panm
    L.D = rp * (1 - panm) * sstep(2, 8, L.H) - 0.10 * crack
    ins = L.outline(88, 0.13, 1 / 36.0)
    L.foot(ins, 24, top=5, low=-13, rise=0.7)
    # ---- colours
    sand = lerp('#d9773c', '#bf5a2d', 0.5 + 0.7 * L.noise(40, 4, 6))
    sand = lerp(sand, '#eaa35f', 0.40 * sstep(-0.1, 0.6, L.noise(22, 4, 7)))
    sand = tint(sand, 1 + 0.07 * L.photo('dune', 44) + 0.05 * L.photo('sand', 24))
    sand = lerp(sand, tint('#d6a258', 1 + 0.07 * L.photo('dune', 40)), 0.85 * sstep(28, 6, ins))
    clay = tint(lerp('#f3e9d6', '#e0cfb2', 0.5 + 0.8 * L.noise(12, 4, 8)), 1 + 0.05 * L.photo('salt', 30) - 0.14 * crack)
    col = lerp(sand, clay, panm)
    col = lerp(col, '#93864f', sstep(0.2, 0.5, L.noise(8, 4, 9)) * sstep(1.02, 1.15, pan) * sstep(1.55, 1.25, pan) * 0.45)      # dry grass
    col = tint(col, 1 - 0.55 * trees_v2.shadows(L, TREES) * panm)
    parts, tex = L.finish(NAME, col, nvert=2100, fit_sigma=0.4, ambient=0.34, ao_strength=0.6, elevation=30, sun_soft=0.04, sun=(1.06, 1.0, 0.88), sky=(0.90, 0.94, 1.08))
    parts += trees_v2.dead_trees(TREES, 2.0, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
