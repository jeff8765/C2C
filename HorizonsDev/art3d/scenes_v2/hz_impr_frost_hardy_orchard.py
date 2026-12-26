# -*- coding: utf-8 -*-
"""Frost-Hardy Orchard (green Mars / Moon): rows of low apple trees full of red fruit, mown alleys, a dense hedge against the
north wind, a small timber shed with crates."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import trees_v2           # noqa: E402

NAME = 'hz_impr_frost_hardy_orchard'
TERRAINS = ['green_mars', 'grassland', 'taiga']


def build(n=768):
    T = Tile(NAME, 52)
    X, Y = T.X, T.Y
    rng = np.random.default_rng(3)
    ct, st = math.cos(0.10), math.sin(0.10)
    u, v = X * ct + Y * st, -X * st + Y * ct                                       # rows run north-south, a little askew
    pitch = 24.0
    row = np.abs(np.mod(u + pitch / 2, pitch) - pitch / 2)                          # distance from the nearest row
    field = sstep(0, 7, 71 - np.abs(X) + 3 * T.noise(16, 4, 1)) * sstep(0, 7, 62 - np.abs(Y + 9) + 3 * T.noise(14, 4, 2))
    a = np.maximum(0.96 * field, 0.85 * sstep(0, 9, 8 - np.abs(Y - 66) + 2.5 * T.noise(9, 4, 3)) * sstep(0, 8, 78 - np.abs(X)))
    a = a * sstep(92, 84, np.maximum(np.abs(X), np.abs(Y)))
    grass = tint(lerp('#6d7d22', '#8a9634', 0.5 + 0.9 * T.noise(18, 4, 4)), 1 + 0.20 * T.photo('grass', 36) + 0.12 * T.photo('lush', 45))
    mown = tint(lerp('#859530', '#9ba53c', sstep(-0.2, 0.2, np.sin(v * 0.9))), 1 + 0.12 * T.photo('grass', 30))
    soil = tint('#6d4e31', 1 + 0.25 * T.photo('earth', 30) + 0.15 * T.noise(3, 3, 5))
    col = lerp(grass, mown, 0.8 * sstep(5.5, 7.5, row + 0.8 * T.noise(5, 3, 6)) * field)
    col = lerp(col, soil, 0.75 * sstep(3.6, 1.8, row + 0.9 * T.noise(4, 3, 7)) * field)
    f1, _, idd = T.cells(2.6, 9)
    fallen = sstep(0.30, 0.18, f1) * (idd < 0.22) * sstep(5.5, 3.5, row) * field
    col = lerp(col, '#b3301f', 0.85 * fallen)
    T.H = 0.7 * T.noise(6, 4, 8) + 0.4 * fallen + 0.5 * sstep(4, 2, row) * field
    F = trees_v2.Foliage(NAME, ['apple', 'apple', 'hedge', 'hedge'], seed=8, bark='#6b5442')
    for i in range(-3, 4):
        for k in range(-3, 3):
            uu, vv = i * pitch, (k + 0.5) * 20.5 - 9 + rng.normal(0, 0.9)
            uu += rng.normal(0, 0.7)
            x, y = uu * ct - vv * st, uu * st + vv * ct
            if abs(x) > 66 or abs(y + 9) > 57 or (x > 34 and y < -40):
                continue
            s = 0.90 + 0.22 * rng.random()
            F.leafy(x, y, 2.5, 14.5 * s, 8.2 * s, layers=3, which=int(rng.integers(2)), start=0.42, trunk=0.7, tone=1.25)
    x = -74.0
    while x < 74:                                                                   # the windbreak: a clipped wall of green
        F.bush(x, 66 + rng.normal(0, 0.8), 3.5, 6.6 + 1.0 * rng.random(), which=2 + int(rng.integers(2)), tone=0.92)
        x += 6.6
    P, B = Paint(4), Build(T)
    pl = P.planks('#8d6b48', 64, 128, 8, upright=True)
    B.cell('wall', P.openings(pl, doors=[(0.32, 0.25, 0.20, 0.75)], windows=[(0.72, 0.35, 0.15, 0.30)]), 64, 32)
    B.cell('end', pl, 48, 40)
    B.cell('roof', P.shingles('#5f6d74', 64, 128, 8), 64, 32)
    B.cell('crate', P.planks('#b08a56', 32, 32, 4), 24, 24)
    B.cell('fruit', np.concatenate([P.stone('#c43a24', 32, 32, 6, 0.45, 0.35)[..., :3], np.ones((32, 32, 1))], -1), 24, 24)
    B.house(52, -52, 14, 19, 12, 7.5, 13)
    for x, y, r in ((38, -57, 20), (34, -52, -8), (39.5, -50.5, 40)):
        B.box3(x, y, r, 4.4, 3.4, 2.6, 'crate', 'fruit', base=False)
    return T.finish(col, a, F, B, tex=256, tree_shade=0.42)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
