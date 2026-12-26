# -*- coding: utf-8 -*-
"""Tundra Meadow (green Mars / Moon): tussocks of sedge with drifts of white cotton-grass and yellow poppies, small dark
pools, a few lichen boulders and dwarf willows. Cover is patchy, so that no pale square shows."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import trees_v2           # noqa: E402

NAME = 'hz_impr_tundra_meadow'
TERRAINS = ['green_mars', 'grassland', 'tundra']


def build(n=768):
    T = Tile(NAME, 63)
    big = T.noise(48, 4, 1)
    a = T.mask(depth=34, cut=6, soft=20, grit=9) * (0.30 + 0.65 * sstep(-0.35, 0.15, big + 0.3 * T.noise(12, 4, 2)))
    wob = 0.42 * T.noise(24, 4, 3) + 0.12 * T.noise(7, 3, 13)
    pq = np.minimum(np.hypot((T.X - 22) / 17.0, (T.Y - 24) / 9.5), np.hypot((T.X + 36) / 12.5, (T.Y + 12) / 7.5)) + wob
    pq = np.minimum(pq, np.hypot((T.X - 52) / 8.5, (T.Y + 46) / 5.5) + wob)                 # three pools
    pq = np.minimum(pq, np.hypot((T.X - 38) / 8.0, (T.Y - 15) / 8.5) + wob)
    a = np.maximum(a, 0.96 * sstep(1.6, 1.2, pq))
    pool = sstep(1.0, 0.93, pq)
    f1, f2, idd = T.cells(5.2, 5, 1.0, bend=2.0)                                       # tussocks
    tus = sstep(0.62, 0.20, f1) * (idd > 0.25)
    T.H = 0.55 * tus * (0.6 + 0.6 * idd) + 0.55 * T.noise(3, 4, 6) + 0.4 * T.noise(9, 3, 16)
    T.H = T.H * (1 - pool) - 0.55 * sstep(1.08, 0.98, pq)
    base = tint(lerp('#6f7f24', '#949238', 0.5 + 0.9 * T.noise(20, 4, 7)), 1 + 0.22 * T.photo('grass', 30) + 0.16 * T.photo('scrub', 45))
    sedge = tint(lerp('#8b9a34', '#b5a548', idd), 1 + 0.25 * T.photo('grass', 22.5, 3))
    col = lerp(base, sedge, 0.7 * tus)
    col = lerp(col, tint('#7f4a34', 1 + 0.2 * T.photo('moss', 36)), 0.55 * sstep(0.12, 0.45, T.noise(22, 4, 8)))      # reddish mosses
    g1, _, gid = T.cells(2.4, 9)                                                         # flowers, in drifts
    dw, dy = sstep(0.0, 0.30, T.noise(36, 4, 10)), sstep(0.05, 0.32, T.noise(30, 4, 11))
    dot = sstep(0.46, 0.26, g1) * sstep(1.05, 1.25, pq)
    col = lerp(col, '#f4f1e4', 0.95 * dot * (gid < 0.60 * dw))
    col = lerp(col, '#f2c928', 0.95 * dot * ((gid > 0.6) & (gid < 0.6 + 0.35 * dy)))
    col = lerp(col, '#b65c9a', 0.90 * dot * (gid > 0.985))
    T.H = T.H + 0.5 * dot * ((gid < 0.55 * dw) | (gid > 0.6))
    col = lerp(col, tint('#56521f', 1 + 0.2 * T.photo('moss', 30)), 0.55 * sstep(1.40, 1.02, pq))                 # dark wet moss round the water
    water = lerp('#4b5c4c', '#3f6875', sstep(0.98, 0.80, pq))                                  # like the rivers of the game, brown at the edge
    water = lerp(water, '#7fa3ad', 0.45 * sstep(0.25, 0.6, T.noise(9, 3, 12, ) + 0.2))                     # a breath of wind on it
    col = lerp(col, water, pool)
    P, B = Paint(6), Build(T)
    B.cell('cotton', P.blades('#5d6f30', '#a9b054', 64, 64, 34, 0.35, '#fbfaf2', 15), 64, 64)
    B.cell('poppy', P.blades('#55702c', '#9aac4a', 64, 64, 34, 0.35, '#f4c81e', 12), 64, 64)
    B.cell('sedge', P.blades('#6b6f2e', '#c4b45e', 64, 64, 44, 0.45), 64, 64)
    B.cell('rock', P.stone('#a8a294', 64, 64, 9, 0.9, 0.16), 48, 48)
    rng = np.random.default_rng(4)
    dry = np.clip(a * (1 - pool) * 1.2, 0, 1)
    for x, y in T.scatter(20, 15, 1, dry * dw):
        B.cross(x, y, 8.5 + 2 * rng.random(), 6.5 + 2 * rng.random(), 'cotton', turn=rng.random() * 3)
    for x, y in T.scatter(12, 17, 2, dry * dy):
        B.cross(x, y, 8 + 2 * rng.random(), 6 + 1.5 * rng.random(), 'poppy', turn=rng.random() * 3)
    for x, y in T.scatter(16, 16, 3, dry):
        B.cross(x, y, 9 + 3 * rng.random(), 7 + 2 * rng.random(), 'sedge', turn=rng.random() * 3)
    F = trees_v2.Foliage(NAME, ['hedge', 'birch'], seed=6, bark='#6b5442', palettes={0: ('#3a4a22', '#8a9a4a', '#5a4632'), 1: ('#5a5a20', '#c4a63c', '#5a4632')})
    for x, y in T.scatter(11, 24, 4, dry):
        F.bush(x, y, 1.6, 3.4 + 1.8 * rng.random(), which=int(rng.integers(2)), tone=0.95)
    for x, y in T.scatter(6, 34, 5, dry):                                                 # boulders: low six-sided stones
        r = 2.6 + 2.0 * rng.random()
        B.rock(x, y, r, r * (0.75 + 0.35 * rng.random()), 'rock', seed=int(x * 7 + y * 3) % 97)
    return T.finish(col, a, F, B, tex=512, tree_shade=0.40, ao_radius=9, ao_strength=0.6)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
