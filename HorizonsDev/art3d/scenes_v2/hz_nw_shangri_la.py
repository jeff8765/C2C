# -*- coding: utf-8 -*-
"""Shangri-La, Titan: a sea of long dark dunes on tan plains, forking like a Y and parting round a bright rough island of ice."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import importlib          # noqa: E402
import k_space            # noqa: E402
ks = importlib.reload(k_space)        # the pool may still hold an older one in memory

NAME = 'hz_nw_shangri_la'
TERRAINS = ['titan']
PERIOD = 8.6
# islands of ice bedrock: x, y, radius that the wind has to pass
ISLES = [(13.0, 13.0, 23.0), (-45.0, -23.0, 8.5), (48.0, -31.0, 6.0)]
# places where one dune becomes two: x, y, +1 opens to the east, -1 to the west
FORKS = [(-26, 30, 1), (-14, -14, -1), (30, -20, 1), (-52, 4, -1), (8, -44, 1), (52, 8, -1), (-8, 52, -1), (-34, -48, 1), (40, 44, 1), (22, -58, -1)]


def build(n=768):
    L = Land(n, 180, 271)
    X, Y = L.X, L.Y
    # ---- the wind: lines of flow that bend round the islands; the dunes lie along them
    wx, wy = warp(X, Y, 5.5, 1 / 40.0, 5, 3)
    psi = wy + 0.0016 * (wx + 20) ** 2 - 0.05 * wx
    for px, py, pr in ISLES:
        rr = np.maximum(np.hypot(wx - px, wy - py), 0.75 * pr)
        psi = psi - 0.92 * pr * pr * (wy - py) / (rr * rr)
    ph = psi / PERIOD
    for px, py, s in FORKS:
        ph = ph + s * np.arctan2(wy - py, (wx - px)) / (2 * math.pi)
    ph = ph + 0.075 * L.noise(10, 4, 1)
    t = ph - np.floor(ph)
    d = np.abs(t - 0.5)
    big = 0.74 + 0.85 * fbm(X, Y * 2.2, 1 / 30.0, 3, 91)                                               # they swell and thin out along their length
    w = 0.35 * np.clip(big, 0.40, 1.22)
    prof = np.clip(1 - d / w, 0, 1)
    dune = prof ** 0.85
    # ---- islands: hummocks of ice, cut by old rivers, higher than any dune
    isle = np.zeros(X.shape)
    for i, (px, py, pr) in enumerate(ISLES):
        qx, qy = X - px, Y - py
        e = np.hypot(qx / (1.30 * pr), (qy - 0.12 * qx) / (0.80 * pr)) + 0.50 * L.noise(max(7.0, 0.65 * pr), 5, 10 + i) + 0.16 * L.noise(5, 4, 20 + i)
        isle = np.maximum(isle, sstep(1.0, 0.55, e) * min(1.0, 0.08 + pr / 25.0))
    hum = 0.55 * L.ridges(12, 6, 3) + 0.45 * L.ridges(5.5, 5, 4)
    G = -0.6 + 0.6 * L.noise(26, 4, 5) + 0.15 * L.noise(5, 4, 6)
    lee = np.zeros(X.shape)                                                                         # calm water behind the big island: no dunes there
    px, py, pr = ISLES[0]
    lee = sstep(0, 12, X - px) * sstep(34, 14, X - px) * sstep(9, 2, np.abs(Y - py + 1.5 + 2.5 * L.noise(14, 3, 7)))
    dune = dune * (1 - sstep(0.02, 0.20, isle)) * (1 - 0.95 * lee)
    G = G + 3.7 * big * dune
    ice = isle * (2.6 + 9.0 * hum)
    ice, L.flow = erode(ice, L.dx, 26000, 4, ero=0.32, dep=0.25, wet=sstep(0.05, 0.3, isle))
    G = np.maximum(G, G * (1 - isle) + ice)
    ins = L.outline(89, 0.16, 1 / 30.0)
    ks.seat(L, G, ins, 27, hi=5.4, top=3.0, low=-12, rise=0.18, curve=0.010, k=0.92)
    L.alpha = np.maximum(L.fade(ins - 14, 18, 0.5, 3), sstep(0.03, 0.30, dune) * L.fade(ins, 20, 0.45, 4))      # the dunes run out as fingers beyond the tan plains
    L.alpha = np.maximum(L.alpha, 0.007 * (ins > 0))                                                # invisible, but it keeps the mesh whole between the fingers
    # ---- colours: hydrocarbon sand, tan plains, dirty ice
    N = normals(G, L.dx, 0.6)
    tan = lerp('#b98a58', '#d8ae78', 0.5 + 0.9 * L.noise(20, 5, 12))
    tan = tint(tan, 1 + 0.10 * L.photo('plain', 40) + 0.08 * L.photo('sand', 26))
    sand = lerp('#38241a', '#5e4029', np.clip(prof * 0.7 + 0.35 * L.noise(12, 4, 13), 0, 1))
    sand = tint(sand, 1 + 0.10 * L.photo('dune', 30) + 0.07 * np.sin((X * 0.3 + Y) * 4.2 + 3 * L.noise(6, 3, 14)))
    col = lerp(tan, sand, sstep(0.03, 0.22, dune))
    rock = lerp('#c7a67c', '#f3e3c6', np.clip(0.15 + 1.1 * hum + 0.3 * L.noise(7, 4, 15), 0, 1))
    rock = tint(rock, 1 + 0.16 * L.photo('crag', 30) + 0.08 * L.photo('ice', 26))
    rock = lerp(rock, '#7d5a3c', 0.55 * sstep(0.45, 0.85, L.flow))                                        # dark sediment in the dry river beds
    col = lerp(col, rock, sstep(0.06, 0.24, isle))
    col = tint(col, 1 + 0.12 * np.clip(L.cavity(1.1) / 0.5, -1.4, 1))
    return L.finish(NAME, col, nvert=2700, vweight=1 + 0.5 * (isle > 0.1), ambient=0.52, ao_strength=0.7, ao_radius=11, elevation=33,
                    shadow_strength=0.72, sun_soft=0.16, sky=(1.10, 0.98, 0.84), sun=(1.10, 0.98, 0.80))


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
