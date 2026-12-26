# -*- coding: utf-8 -*-
"""Monument Valley: the two Mittens and Merrick Butte - sheer red sandstone on skirts of banded shale and rubble."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import extras as ex       # noqa: E402

NAME = 'hz_nw_monument_valley'
TERRAINS = ['desert', 'scrub', 'badland']
# x, y, half axes, turn, skirt height, tower height; the thin ones are the thumbs of the Mittens
BUTTES = [(-37, 20, 17, 11, 0.25, 19, 66), (-17, 13, 4.2, 3.6, 0.3, 14, 47), (37, 33, 16, 11, -0.2, 18, 63), (17, 29, 4.0, 3.4, 0.0, 13, 45),
          (13, -27, 18, 13, 0.1, 17, 54), (-49, -33, 4.5, 3.6, 0.5, 9, 30)]


def tower(seed, a, b, turn, hs, ht):
    H = ht - hs + 5
    T = ex.Turned([(1.10, 0), (1.03, H * 0.10), (1.0, H * 0.35), (0.96, H * 0.75), (0.93, H * 0.95), (0.80, H), (0.0, H + 0.5)], w=384 if a > 8 else 160, h=224 if a > 8 else 128, seed=seed, smooth=False)
    T.plan(a, b, 4.6, turn)
    T.rad = T.rad * (1 + 0.16 * T.ring(2.6, 0.0, 2, 9))                          # no two sides alike
    big = T.ring(5.0, 0.012, 3, 1)                                              # buttresses
    joint = T.ring(26.0, 0.030, 4, 2, mode=1)                                    # vertical joints, 0..1 ridged
    ledge = sstep(0.55, 0.9, 0.5 + 0.9 * T.ring(3.0, 0.42, 3, 3))               # horizontal breaks
    side = sstep(H * 1.0, H * 0.93, T.z)
    r = 1 + side * (0.13 * big - 0.12 * sstep(0.55, 0.95, joint) - 0.05 * ledge)
    T.rad = T.rad * r
    T.z = T.z + (1 - side) * 1.6 * T.flat(9, 4, 4) + side * 1.6 * big * sstep(0.7, 1.0, T.S)
    return T, joint, ledge, side, H


def build(n=768):
    L = Land(n, 180, 141)
    X, Y = L.X, L.Y
    H = 2.6 + 1.5 * L.noise(34, 5, 1) + 0.5 * L.noise(9, 4, 2)
    rise = np.zeros(X.shape)
    for i, (x, y, a, b, turn, hs, ht) in enumerate(BUTTES):
        c, s = math.cos(turn), math.sin(turn)
        u, v = (X - x) * c + (Y - y) * s, -(X - x) * s + (Y - y) * c
        d = (np.abs(u / a) ** 3.0 + np.abs(v / b) ** 3.0) ** (1 / 3.0)
        d = (d - 1) * math.sqrt(a * b) + 1.4 * L.noise(8, 4, 10 + i) + 2.8 * (0.5 - ridge(np.arctan2(v, u) * 2.2, d * 0.1, 1.0, 3, 20 + i))
        z = hs * (1 - np.clip(d / (hs * 1.55), 0, 1)) ** 1.35
        q = z / hs                                                               # shale ledges in the skirt
        z = z + 1.5 * (sstep(0.62, 0.70, q) - 0.5) * sstep(0.35, 0.6, q) + 1.0 * (sstep(0.36, 0.43, q) - 0.5) * sstep(0.2, 0.33, q)
        rise = np.maximum(rise, np.maximum(z, 0))
    H = H + rise
    H, L.flow = erode(H, L.dx, 60000, 4, ero=0.22, dep=0.45, wet=sstep(4, 9, H) * 0.9 + 0.1)
    L.H = H
    ins = L.outline(87, 0.14, 1 / 36.0)
    L.foot(ins, 24, top=4, low=-12, rise=0.6)
    N = normals(L.H, L.dx, 0.7)
    # ---- colours of the ground: red dunes, banded shale in the skirts, fallen blocks, sagebrush
    sand = tint(lerp('#c4703c', '#a9552e', 0.5 + 0.8 * L.noise(30, 4, 5)), 1 + 0.10 * L.photo('dune', 44) + 0.10 * L.photo('sand', 24) + 0.08 * L.photo('plain', 34))
    shale = ramp(np.mod(L.H * 0.42 + 0.22 * L.noise(20, 3, 6), 1.0), [(0, '#8e4028'), (0.30, '#a65232'), (0.45, '#7c3722'), (0.62, '#b7663f'), (0.80, '#93452b'), (1, '#8e4028')])
    shale = tint(shale, 1 + 0.18 * L.photo('pebble', 26) + 0.14 * L.photo('crag', 32))
    col = lerp(sand, shale, sstep(6.0, 9.5, L.H + 1.2 * L.noise(6, 4, 7)))
    f1, f2, cid = cells(X, Y, 1 / 2.8, 41)
    blocks = sstep(0.42, 0.24, f1) * (cid > 0.72) * sstep(4.5, 7, L.H) * sstep(20, 13, L.H)
    col = lerp(col, tint('#b8603c', 0.85 + 0.5 * cid), 0.8 * blocks)
    L.D = 0.9 * blocks + 0.12 * L.noise(2.2, 3, 8)
    sage = sstep(0.05, 0.4, L.noise(15, 4, 9)) * sstep(6.5, 4.5, L.H) * sstep(6, 20, ins)
    tc, cov = L.trees(sage * 0.55, 3.0, 0.85, 1.1, dark='#5a5a38', light='#8c8a5a')
    col = lerp(col, tc, 0.85 * cov)
    # ---- the towers
    crowd = ex.Crowd(L, NAME)
    for i, (x, y, a, b, turn, hs, ht) in enumerate(BUTTES):
        T, joint, ledge, side, h = tower(60 + i, a, b, turn, hs, ht)
        T.build(centre=(x, y, 2.0 + hs - 4.5))
        red = lerp('#c65f38', '#a84a2e', 0.5 + 0.8 * T.ring(4, 0.05, 4, 5))
        red = lerp(red, '#de8d5a', 0.55 * sstep(0.35, 0.75, 0.5 + 0.7 * T.ring(9, 0.10, 4, 6)))
        varnish = sstep(0.05, 0.40, T.ring(20, 0.012, 4, 7)) * sstep(h * 0.15, h * 0.5, T.z)
        red = lerp(red, '#6d3426', 0.50 * varnish)                                # desert varnish in long streaks
        red = lerp(red, '#83392a', 0.62 * sstep(0.62, 0.97, joint) * side)
        cap = tint(lerp('#c98457', '#a8623e', 0.5 + 0.9 * T.flat(8, 5, 10)), 1 + 0.35 * T.flat(1.8, 4, 11))        # cap rock, seen from above
        red = red * side[..., None] + cap * (1 - side)[..., None]
        red = lerp(red, '#e0a074', 0.35 * sstep(0.86, 0.92, T.S) * side)
        red = tint(red, 1 + side * (0.18 * T.ring(40, 0.6, 4, 8) - 0.12 * ledge))
        thin = a < 8
        crowd.add(T, red, tex=(126, 110) if thin else (340 if i == 0 else 256, 190 if i == 0 else 170), seg=10 if thin else 26, nrow=8 if thin else 11)
    crowd.cast()
    parts, tex = L.finish(NAME, col, nvert=1500, ambient=0.48, ao_strength=0.8, sun=(1.06, 1.0, 0.88))
    crowd.finish(parts, tex, ambient=0.56, sun=(1.06, 1.0, 0.88))
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
