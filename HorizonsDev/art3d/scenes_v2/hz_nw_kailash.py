# -*- coding: utf-8 -*-
"""Mount Kailash: a great four-sided pyramid of dark rock with ledges of snow, a white summit cap, the famous gully down
its south face, standing on a plinth of buttresses between lower brown ridges."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403

NAME = 'hz_nw_kailash'
TERRAINS = ['rocky', 'jagged', 'permafrost', 'tundra']


def build(n=768):
    L = Land(n, 180, 33)
    X, Y = L.X, L.Y
    cx, cy = 2.0, 14.0
    # ---- the pyramid: four faces with their own slopes; the south face turned a little towards the sun
    wx, wy = warp(X - cx, Y - cy, 3.0, 1 / 30.0, 5, 3)
    ang = 0.30
    face = []
    for a, k in ((-math.pi / 2 + ang, 1.0), (ang, 1.10), (math.pi / 2 + ang, 1.08), (math.pi + ang, 1.02)):        # south, east, north, west
        face.append((wx * math.cos(a) + wy * math.sin(a)) * k)
    m = face[0]
    for f in face[1:]:
        m = smax(m, f, 5.0)                                              # arêtes, a little blunt
    m = np.maximum(0.86 * m + 0.14 * np.hypot(wx, wy), 0)
    P = np.interp(m + 2.5 * L.noise(30, 3, 21), [0, 6, 12, 18, 24, 31, 38, 45, 53, 62, 74, 92], [90, 89, 85.5, 79.5, 71, 58, 44.5, 32.5, 23, 16, 9, 2])       # snow dome, steep walls, plinth
    P = L.blur(P, 1.2) + sstep(12, 26, m) * 4.6 * (L.ridges(24, 4, 2) - 0.45)
    # ---- lower ridges to both sides and a broken plinth in front
    ridge_w = crest(X, Y, smooth_line([(-10, 18), (-34, 24), (-58, 14), (-84, 22)], 60), [62, 50, 33, 12], 1.05, 1.15, 0.0)
    ridge_e = crest(X, Y, smooth_line([(12, 18), (36, 26), (60, 20), (86, 30)], 60), [58, 43, 30, 10], 1.05, 1.1, 0.0)
    spur1 = crest(X, Y, smooth_line([(-12, -6), (-24, -30), (-30, -58)], 50), [38, 23, 6], 0.95, 0.95, 0.0)
    spur2 = crest(X, Y, smooth_line([(20, -4), (34, -26), (46, -50)], 50), [36, 20, 5], 0.95, 0.95, 0.0)
    low = np.maximum.reduce([ridge_w, ridge_e, spur1, spur2])
    low = low + sstep(4, 20, low) * (12.0 * (L.ridges(20, 6, 4) - 0.45) + 1.6 * L.noise(6, 5, 6))
    base = 8 + 7 * L.noise(26, 6, 7) + 10 * sstep(80, 20, L.R) + 6 * (L.ridges(17, 5, 8) - 0.4)
    H = smax(smax(P, low, 5.0), base, 5.0)
    # ---- the gully, slightly crooked
    ca, sa = math.cos(ang), math.sin(ang)
    xr, yr = (X - cx) * ca + (Y - cy) * sa, -(X - cx) * sa + (Y - cy) * ca
    wig = 1.8 * fbm(yr, yr * 0, 1 / 13.0, 3, 40) - 1.0
    gdist = (xr - wig) / (1.6 + 0.05 * np.clip(-yr, 0, 60))
    gul = np.exp(-gdist ** 2) * sstep(-8, -18, yr) * sstep(30, 42, H) * sstep(80, 72, H)
    H = H - 6.0 * gul
    H, L.flow = erode(H, L.dx, 80000, 4, ero=0.32, dep=0.3, wet=sstep(12, 34, H) * sstep(84, 68, H))
    # ---- beds dip a little to the right; ledges on the walls only, each one breaks off here and there
    q = P * 0.35 + H * 0.65 + 1.2 * L.noise(40, 3, 5) + 0.09 * X
    b = np.interp(q, [20, 29, 36, 40.5, 49, 53, 60.5, 64, 71, 76, 84, 95], np.arange(12.0))          # beds of very unequal thickness
    f = b - np.floor(b)
    bed = np.floor(b)
    wall = sstep(28, 38, H) * sstep(84, 76, H)
    H = H + wall * 2.6 * (sstep(0.30, 0.70, f) - f)
    L.H = H
    L.D = sstep(46, 26, H) * (0.55 * L.noise(2.4, 4, 90) + 0.5 * (L.ridges(5, 4, 91) - 0.4))
    ins = L.outline(86, 0.18, 1 / 36.0)
    L.foot(ins, 27, top=6, low=-13, rise=0.65)
    # ---- colours
    N = normals(L.H, L.dx, 0.8)
    rock = lerp('#6a625e', '#958a80', 0.5 + 0.5 * np.sin(bed * 2.4 + 0.6 * L.noise(26, 3, 6)))
    rock = tint(rock, 1 + 0.24 * L.photo('crag', 40) + 0.20 * L.photo('cliff', 30, 3))
    rock = tint(rock, 1 + 0.12 * np.clip(L.cavity(1.5) / 0.7, -1.4, 1))
    hillc = tint(lerp('#7b7067', '#9b8d7a', 0.5 + 0.9 * L.noise(14, 5, 7)), 1 + 0.30 * L.photo('pebble', 30) + 0.24 * L.photo('crag', 40) + 0.16 * L.photo('relief', 44))
    turf = tint('#767549', 1 + 0.18 * L.photo('scrub', 40))
    hillc = lerp(hillc, turf, 0.55 * sstep(0.0, 0.45, L.noise(16, 4, 8)) * sstep(0.7, 0.9, N[..., 2]))
    col = lerp(hillc, rock, sstep(22, 36, H + 5 * L.noise(12, 4, 9)))
    keep = np.random.default_rng(4).random(40)[(bed.astype(int) + 7) % 40]                       # some beds hold much snow, some none
    wd = 0.10 + 0.22 * keep + 0.10 * L.noise(20, 3, 10)
    ledge = wall * sstep(0.74 - wd, 0.80 - wd, f) * sstep(1.02, 0.90, f) * sstep(-0.25, 0.10, L.noise(24, 4, 12) + 0.35 * keep + 0.008 * (H - 52))
    cap = sstep(66, 73, H + 7 * L.noise(19, 4, 11) + 4 * (f - 0.5) - 3 * (Y > cy))
    lee = L.snow(23, 9, (0.60, 0.80), 15, hollow=1.6) * 0.95                                     # drifts in the hollows of the ridges
    fan = sstep(0.25, 0.75, gul) * sstep(26, 36, H) + 0.9 * np.exp(-(gdist / 2.2) ** 2) * sstep(44, 34, H) * sstep(22, 30, H) * sstep(-6, -16, yr)
    snow = np.clip(np.maximum.reduce([ledge * 0.95, cap, fan, lee]), 0, 1)
    col = lerp(col, tint(np.array([0.97, 0.985, 1.0]), 1 + 0.035 * L.photo('ice', 50)), snow)
    return L.finish(NAME, col, nvert=2400, vweight=1 + 0.7 * sstep(30, 90, L.H), uvwarp=0.35, sharpen=0.55, ambient=0.57, ao_strength=0.75)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
