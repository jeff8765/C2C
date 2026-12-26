# -*- coding: utf-8 -*-
"""Guano: a dark stepped rock knoll thickly crusted with chalk-white and yellowish guano, white seabirds standing on it and
gliding round it, a trench where diggers have worked with sacks beside it."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_mineral as km    # noqa: E402
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_guano'
TERRAINS = ['desert', 'plains', 'rocky']
ZOOM = 1.45


def build(n=768):
    O = km.Ore(NAME, 344, n)
    L, X, Y = O.L, O.X, O.Y
    for x, y, r, h in ((0, 14, 21, 38), (-21, 11, 15, 25), (21, 9, 15, 28), (-9, 27, 13, 28), (12, 27, 13, 31), (-31, -3, 10, 13), (31, -5, 10, 14), (4, -6, 12, 14), (-14, -9, 9, 9)):
        O.block(x, y, 0.92 * r, 0.80 * h, tilt=0.10, steep=(3.0, 6.0), bevel=0)
    O.rubble(24, 1.4, 4.0, 26, 46)
    H = O.land(crack=0.2, grain=0.7, period=8.0)
    rock = O.rock('#4a3d32', '#857261', 'crag', 26, beds=(6.0, 0.10))
    N = O.N
    lie = sstep(0.42, 0.70, N[..., 2] + 0.14 * L.noise(5, 4, 61)) * sstep(2, 7, H + 3 * L.noise(9, 3, 62))               # thick on ledges and tops
    x3 = sc.fbm(X / 1.5, H / 9.0, 1.0, 4, 63)
    run = sstep(-0.10, 0.30, x3 + 0.45 * sstep(4, 24, H) - 0.20) * sstep(3, 9, H) * (1 - lie)                              # white streaks run down the faces
    crust = tint(lerp('#efe6c4', '#ffffff', np.clip(0.55 + 0.8 * L.noise(6, 4, 64), 0, 1)), 1 + 0.08 * L.noise(2.2, 3, 65))
    crust = lerp(crust, '#dcc37a', 0.45 * sstep(0.1, 0.5, L.noise(11, 4, 66)))
    rock = lerp(rock, crust, np.clip(lie + 0.80 * run, 0, 1))
    col = O.mix(O.ground('#94835f', '#b9a881', 'pebble'), rock, 0.1)
    splash = sstep(0.25, 0.6, L.noise(4, 4, 67)) * sstep(48, 26, np.hypot(X, Y)) * (1 - O.on)
    col = lerp(col, '#efe9d6', 0.75 * splash)
    B = O.build(z=1.5)
    P = Paint(2)
    B.cell('bird', km.bird(), 64, 64)
    B.cell('gull', km.gull(), 64, 64)
    B.cell('sack', kp.cloth('#d9c39a'), 56, 28)
    B.cell('meal', km.solid(np.ones((16, 16, 3)) * C('#f5eed8')), 20, 20)
    B.cell('wood', P.logs('#8f6d45', 16, 64, 1), 40, 14)
    B.cell('iron', P.plaster('#7d848c', 16, 32, foot=None), 24, 14)
    rng = np.random.default_rng(8)
    for x, y, w in ((-3, 13, 9.5), (6, 17, 9.0), (-20, 12, 9.0), (-13, 25, 8.0), (19, 10, 9.5), (26, 5, 8.0), (11, 28, 8.5), (3, -5, 8.5), (-29, -2, 8.0), (-9, 6, 8.0)):
        km.perch(B, x, y, O.at(x, y) - 0.2, w, 'bird', flip=rng.random() < 0.5)
    for x, y, z, w, t in ((-26, -8, 34, 15, 0.7), (25, -14, 41, 16, -0.9), (4, -20, 27, 13, 0.2)):
        km.glide(B, x, y, z, w, 'gull', t, 0.3)
    kp.heap(B, 18, -24, 6.5, 4.6, 'meal', tone=1.08)
    kp.turned(B, 29, -22, kp.SACK, 'sack', top='meal')
    kp.turned(B, 6.5, -28, kp.SACK, 'sack', top='meal')
    km.beam(B, (22, -26, B.z), (17.5, -21, B.z + 13), 0.8, 'wood', 1.1)                                            # shovel in the heap
    km.beam(B, (22.4, -26.4, B.z + 0.2), (21.2, -25.1, B.z + 3.4), 2.6, 'iron', 1.1, h=0.4)
    return O.finish(col, B, nvert=820)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
