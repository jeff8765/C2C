# -*- coding: utf-8 -*-
"""Malachite: a brown weathered outcrop whose broken face swells into bunches of vivid green kidneys with light and dark
bands; green lumps and grey spoil at its foot."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_mineral as km    # noqa: E402
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_malachite'
TERRAINS = ['plains', 'desert', 'rocky']
ZOOM = 1.45


def build(n=768):
    O = km.Ore(NAME, 322, n)
    L, X, Y = O.L, O.X, O.Y
    for x, y, r, h in ((-22, 17, 15, 24), (-4, 24, 15, 31), (17, 20, 14, 26), (31, 9, 12, 17), (-35, 5, 11, 14)):
        O.block(x, y, r, 0.9 * h, steep=(3.0, 6.5), bevel=1, tilt=0.35)
    rng = np.random.default_rng(5)
    kid = []
    for x, y, s in ((-13, 6, 1.0), (6, 9, 1.15), (-25, -4, 0.65), (22, -1, 0.75)):                                         # bunches of kidneys
        R, top = 11.5 * s, 10.0 * s                                                                                       # the bunch as a whole
        O.dome(x, y, R, top, 1, 0.0)
        for k in range(17):
            a, d = 2.4 * k + 0.5 * rng.random(), 0.235 * R * math.sqrt(k)
            r = (4.6 - 0.10 * k) * s * (0.80 + 0.45 * rng.random())
            zc = top * math.sqrt(max(0.0, 1 - (d / R) ** 2))
            kid.append((x + d * math.cos(a), y + d * math.sin(a), r, r, zc - 0.45 * r))
    for x, y, r in ((-31, -22, 4.2), (-6, -21, 4.8), (7, -27, 3.4), (31, -19, 4.4), (16, -20, 2.8), (-18, -28, 2.8)):       # loose lumps
        kid.append((x, y, r, r * 0.9, 0.5))
        kid.append((x + 0.6 * r, y - 0.4 * r, 0.62 * r, 0.6 * r, 0.6))
    for x, y, r, h, b in kid:
        O.dome(x, y, r, h, 1, b)
    O.rubble(24, 1.2, 3.4, 26, 46)
    H = O.land(crack=0.7, grain=0.35, period=8.0)
    rock = O.rock('#5e4128', '#a87c50', 'crag', 26)
    ore = (O.tag == 1).astype(float)
    d = np.full(X.shape, 9.0)                                                                                               # distance to the nearest kidney's middle: bands
    zz = np.full(X.shape, -50.0)
    for x, y, r, h, b in kid:
        q = np.hypot(X - x, Y - y) / r
        z = np.where(q < 1, b + h * np.sqrt(np.clip(1 - q * q, 0, 1)), -50)
        d, zz = np.where(z > zz, r * np.arcsin(np.clip(q, 0, 1)) + 0.37 * r, d), np.maximum(z, zz)                          # along the curved surface
    band = 0.5 + 0.5 * np.sin(6.283 * (d / 2.3 + 0.20 * L.noise(6, 3, 61)))
    green = lerp(lerp('#0f7a4e', '#2cc489', band), '#b8f5d2', 0.60 * sstep(0.72, 1.0, band))
    green = tint(green, 1.12 + 0.10 * L.noise(5, 3, 63))
    stain = sstep(0.05, 0.40, L.noise(9, 4, 64) + 0.5 * sstep(20, 2, np.abs(Y - 8)) - 0.25) * (1 - ore)                       # green stains on the brown rock
    rock = lerp(rock, tint('#3f9a6c', 1 + 0.2 * L.photo('crag', 20)), 0.60 * stain)
    f1, _, idd = sc.cells(X, Y, 1 / 3.0, 71, 1.0)
    col = O.mix(O.ground('#8b7048', '#b3946a', 'earth'), lerp(rock, green, L.blur(ore, 0.15)))
    return O.finish(col, O.build(), nvert=900, ao_radius=7.0)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
