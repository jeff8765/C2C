# -*- coding: utf-8 -*-
"""Avenue of the Baobabs: bottle trunks with thin flat crowns on both sides of a red dirt road, rice ponds beside it."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import extras as ex       # noqa: E402
import trees_v2           # noqa: E402

NAME = 'hz_nw_baobabs'
TERRAINS = ['scrub', 'plains']
# x, y, height, trunk radius
TREES = [(-33, 52, 60, 6.0), (-1, 58, 54, 5.4), (-37, 24, 66, 7.0), (2, 28, 58, 6.2), (-26, -5, 56, 6.4), (18, 2, 63, 6.8), (-15, -36, 50, 6.6), (34, -26, 57, 7.2),
         (55, 26, 44, 4.8), (-62, -8, 40, 4.6)]


def road(X, Y):
    """distance from the middle of the road, which swings from the back to the front right"""
    return X - (-16 - 0.42 * (Y - 40) + 5 * np.sin(Y / 26.0)) * 1.0


def build(n=768):
    L = Land(n, 180, 151)
    X, Y = L.X, L.Y
    d = road(X, Y)
    H = 3.0 + 1.1 * L.noise(30, 5, 1) + 0.35 * L.noise(6, 4, 2)
    way = sstep(7.5, 4.0, np.abs(d) + 0.8 * L.noise(7, 4, 3))
    rut = np.exp(-((np.abs(d) - 2.2) / 0.9) ** 2)
    H = H * (1 - 0.6 * way) + way * (1.5 - 0.35 * rut)
    pond = sstep(1.0, 0.86, np.hypot((X - 44) / 25.0, (Y + 2) / 14.0) + 0.22 * L.noise(17, 4, 4))
    pond = np.maximum(pond, sstep(1.0, 0.86, np.hypot((X + 56) / 17.0, (Y - 38) / 11.0) + 0.22 * L.noise(14, 4, 5)))
    H = H * (1 - pond) + 1.0 * pond
    for x, y, h, r in TREES:                                                   # little mounds and buttress roots
        q = np.hypot(X - x, Y - y)
        H = np.maximum(H, 2.6 + 2.4 * np.exp(-(q / (1.9 * r)) ** 2) * (0.75 + 0.5 * ridge(np.arctan2(Y - y, X - x) * 2.2, q * 0.05, 1.0, 3, int(x) + 70)))
    L.H = H
    ins = L.outline(86, 0.16, 1 / 34.0)
    L.foot(ins, 26, top=3.2, low=-12, rise=0.3)
    earth = tint(lerp('#b0683c', '#8e5230', 0.5 + 0.8 * L.noise(26, 4, 6)), 1 + 0.12 * L.photo('earth', 40) + 0.10 * L.photo('pebble', 24))
    grass = tint(lerp('#9a8e46', '#6d7a34', 0.5 + 0.9 * L.noise(18, 4, 7)), 1 + 0.20 * L.photo('scrub', 34) + 0.12 * L.photo('grass', 30))
    col = lerp(earth, grass, sstep(-0.25, 0.25, L.noise(15, 5, 8) + 0.12) * (1 - way))
    col = lerp(col, tint(lerp('#c98a58', '#b3703f', rut), 1 + 0.10 * L.photo('sand', 26)), 0.9 * way)
    wat = lerp('#5f7f86', '#a9bcc0', sstep(-0.2, 0.5, L.noise(14, 4, 9)))
    col = lerp(col, wat, 0.92 * sstep(0.35, 0.75, pond))
    pads = sstep(0.30, 0.18, cells(X, Y, 1 / 2.4, 44)[0]) * sstep(0.0, 0.35, L.noise(8, 3, 10)) * sstep(0.6, 0.9, pond)
    col = lerp(col, '#6f8f3f', 0.85 * pads)
    F = trees_v2.Foliage(NAME, ['baobab', 'baobab', 'acacia'], seed=5, bark='#b0927d')
    crowd = ex.Crowd(L, NAME)
    rng = np.random.default_rng(8)
    for i, (x, y, h, r) in enumerate(TREES):
        T = ex.Turned([(1.42 * r, 0), (1.16 * r, 0.05 * h), (1.02 * r, 0.18 * h), (1.05 * r, 0.42 * h), (0.93 * r, 0.70 * h), (0.74 * r, 0.86 * h), (0.55 * r, 0.93 * h), (0.0, 0.95 * h)],
                      w=192, h=160, seed=80 + i)
        fold = T.ring(8.0, 0.02, 3, 1)
        T.rad = T.rad * (1 + 0.09 * fold + 0.05 * T.ring(3.0, 0.03, 2, 2) + 0.16 * sstep(0.10, 0.0, T.S) * T.ring(9, 0, 2, 3))
        T.build(centre=(x, y, 2.4), lean=(rng.normal(0, 1.5), rng.normal(0, 1.0)))
        bark = lerp('#d2ae94', '#b18d78', 0.5 + 0.8 * T.ring(6, 0.06, 4, 4))
        bark = lerp(bark, '#866a5b', 0.5 * sstep(0.1, 0.5, T.ring(24, 0.03, 4, 5)))
        bark = tint(bark, 1 + 0.14 * T.ring(40, 0.9, 4, 6) - 0.10 * sstep(0.3, 0.6, T.ring(6, 0.8, 3, 7)))
        crowd.add(T, bark, tex=(102, 122), seg=12, nrow=8)
        zt = 2.4 + 0.88 * h
        for k in range(7):                                                     # short thick limbs that carry the flat crown
            a = 2 * math.pi * (k + 0.5 * rng.random()) / 7
            R = r * (1.9 + 0.9 * rng.random())
            F.trunk([(x + 0.25 * r * math.cos(a), y + 0.25 * r * math.sin(a), zt), (x + 0.55 * R * math.cos(a), y + 0.55 * R * math.sin(a), zt + 0.055 * h),
                     (x + R * math.cos(a), y + R * math.sin(a), zt + 0.12 * h)], [0.20 * r, 0.13 * r, 0.05 * r], 4, tone=0.95)
        F.umbrella(x, y, 2.4, h * 1.02, r * 3.1, which=i % 2, layers=4, trunk=0, lift=-0.07, tone=1.1)
    for x, y in ((60, -24), (-52, -40), (20, -58), (-70, 18), (66, 4), (-44, 58), (40, 56), (-8, -62)):
        F.bush(x, y, 2.5, 3.2 + 1.4 * rng.random(), which=2)
    crowd.cast()
    col = F.shade(L, col, 0.42)
    parts, tex = L.finish(NAME, col, nvert=1100, ambient=0.46, ao_strength=0.7)
    crowd.finish(parts, tex, ambient=0.78, ao=0.5, sky=(1.02, 0.98, 0.94), sun=(1.12, 1.0, 0.84))
    F.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
