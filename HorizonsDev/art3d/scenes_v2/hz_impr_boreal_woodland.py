# -*- coding: utf-8 -*-
"""Boreal Woodland (green Mars / Moon): a young cold forest - golden and green larches, dark spruces, white-stemmed birches
over moss, needle litter and bilberry; glades between them; a block of tiles reads as one wood."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import trees_v2           # noqa: E402

NAME = 'hz_impr_boreal_woodland'
TERRAINS = ['green_mars', 'grassland', 'taiga']
COPIES = 9


def build(n=768):
    T = Tile(NAME, 41)
    glade = sstep(-0.42, -0.12, T.noise(52, 3, 1) + 0.25 * T.noise(18, 4, 2))          # 1 = wood, 0 = open
    a = T.mask(depth=30, cut=6, soft=16, grit=7) * (0.25 + 0.75 * glade)
    T.H = 0.9 * T.noise(11, 4, 3) + 0.5 * T.ridges(5, 3, 4) + 0.9 * glade
    moss = tint(lerp('#5a7030', '#7f9042', 0.5 + 0.9 * T.noise(14, 4, 5)), 1 + 0.24 * T.photo('moss', 45) + 0.16 * T.photo('grass', 36))
    litter = tint(lerp('#80613a', '#9c7a48', 0.5 + 0.9 * T.noise(9, 4, 6)), 1 + 0.22 * T.photo('earth', 36) + 0.16 * T.photo('pebble', 30))
    col = lerp(moss, litter, sstep(-0.05, 0.40, T.noise(18, 4, 7) + 0.02) * glade * 0.75)
    f1, _, idd = T.cells(3.6, 8)
    berry = sstep(0.42, 0.25, f1) * (idd < 0.30) * glade
    col = lerp(col, tint(lerp('#7b3a26', '#a8552c', idd * 3.3), 1 + 0.2 * T.photo('moss', 30)), 0.65 * berry)      # bilberry turning red
    T.H = T.H + 0.6 * berry
    F = trees_v2.Foliage(NAME, ['spruce', 'larch', 'larch_gold', 'birch'], seed=4, bark='#8a8078')
    rng = np.random.default_rng(5)
    where = glade * sstep(0.35, 0.8, a) * (0.55 + 0.45 * sstep(-0.3, 0.2, T.noise(28, 3, 9)))
    for k, (x, y) in enumerate(T.scatter(46, 14.0, 3, where)):
        s = 0.80 + 0.35 * rng.random()
        kind = rng.random()
        if kind < 0.34:
            F.conifer(x, y, 2.5, 29 * s, 7.0 * s, layers=5, which=0)
        elif kind < 0.62:
            F.conifer(x, y, 2.5, 32 * s, 6.4 * s, layers=5, which=1, start=0.24)
        elif kind < 0.82:
            F.conifer(x, y, 2.5, 30 * s, 6.4 * s, layers=5, which=2, start=0.24)
        else:
            F.leafy(x, y, 2.5, 26 * s, 7.0 * s, layers=5, which=3, start=0.30, trunk=0.6, tone=1.05)
    for x, y in T.scatter(12, 16, 11, where):
        F.bush(x, y, 2.4, 2.2 + 1.2 * rng.random(), which=3, tone=0.8)
    return T.finish(col, a, F, tex=256, tree_shade=0.52, ambient=0.50)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
