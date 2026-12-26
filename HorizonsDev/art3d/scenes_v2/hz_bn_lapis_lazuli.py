# -*- coding: utf-8 -*-
"""Lapis Lazuli: a pale grey outcrop split open, in the cleft a broad seam of royal blue stone with white calcite and flecks
of gold; blue lumps at its foot and a pickaxe leaning on it."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_mineral as km    # noqa: E402
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_lapis_lazuli'
TERRAINS = ['plains', 'tundra', 'rocky']
ZOOM = 1.45


def build(n=768):
    O = km.Ore(NAME, 311, n)
    L, X, Y = O.L, O.X, O.Y
    for x, y, r, h in ((-20, 14, 15, 27), (-31, -2, 11, 17), (-14, 26, 11, 20), (20, 16, 14, 31), (32, 4, 11, 19), (12, 29, 10, 22), (30, 20, 9, 14)):
        O.block(x, y, r, h)
    for x, y, r, h in ((-1, 14, 11, 19), (3, 25, 10, 24), (-5, 3, 9, 11), (6, 5, 8, 14), (1, -7, 7, 7)):              # the seam between the halves
        O.block(x, y, r, h, tag=1, tilt=0.35)
    O.rubble(15, 1.6, 4.4, 18, 42, tag=1, where=lambda x, y: y < 4 and abs(x) < 34)
    O.rubble(26, 1.2, 3.6, 24, 46)
    H = O.land(crack=0.8, period=8.0)
    rock = O.rock('#77736c', '#c4beb2', 'crag', 26, beds=(5.5, 0.07))
    blue = O.rock('#122c86', '#3e74ea', 'crag', 18, vary=0.22)
    v = 0.6 * L.noise(7, 4, 61) + 0.4 * L.noise(3, 3, 62)
    blue = lerp(blue, '#dfe6f2', 0.85 * sstep(0.07, 0.02, np.abs(v)) * sstep(-0.1, 0.25, L.noise(12, 3, 63)))                   # calcite
    f1, _, idd = sc.cells(X, Y, 1 / 1.9, 77, 1.0)
    gold = sstep(0.34, 0.20, f1) * (idd < 0.30) * sstep(-0.2, 0.2, L.noise(8, 3, 64))
    blue = lerp(blue, '#f7cf5a', gold)
    ore = (O.tag == 1).astype(float)
    veins = sstep(0.05, 0.015, np.abs(L.noise(16, 4, 65) + 0.2 * L.noise(4, 3, 66))) * sstep(26, 8, np.abs(X)) * (1 - ore)    # thin blue veins run into the grey rock
    col = O.mix(O.ground('#83785f', '#aa9d80', 'pebble'), lerp(lerp(rock, '#2f5fd0', 0.8 * veins), blue, L.blur(ore, 0.15)))
    B = O.build()
    P = Paint(2)
    B.cell('wood', P.logs('#a3794a', 16, 64, 1), 40, 14)
    B.cell('iron', P.plaster('#59606a', 16, 32, foot=None), 24, 14)
    km.pick(B, (13, -21, 2.0), (17.5, -10, 19.0), head=12.0, w=1.0)
    return O.finish(col, B, nvert=760)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
