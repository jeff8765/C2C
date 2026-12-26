# -*- coding: utf-8 -*-
"""Yerba Mate: low pruned shrubs with glossy dark green leaves in red earth, leafy branches drying on a wooden rack over a
low fire bed, a sack of green mate."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_yerba_mate'
TERRAINS = ['lush', 'grassland']
ZOOM = 1.45


def build(n=768):
    T = kp.ground(NAME, 205, n)
    a = kp.spot(T, 43, 20, 9, cx=0, cy=-2, sy=0.85) * 0.94
    earth = tint(lerp('#8e4426', '#b1623a', 0.5 + 0.9 * T.noise(11, 4, 1)), 1 + 0.25 * T.photo('earth', 30))
    grass = tint(lerp('#5a7426', '#80923a', 0.5 + 0.8 * T.noise(16, 4, 2)), 1 + 0.25 * T.photo('grass', 30))
    col = lerp(earth, grass, sstep(0.05, 0.4, T.noise(11, 4, 3) + 0.4 * sstep(0.9, 0.2, a)))
    T.H = 0.8 * T.noise(5, 4, 5)
    ring = [(0.55, 13, 0.36, 0.105), (0.34, 12, 0.36, 0.105), (0.14, 9, 0.34, 0.10), (0.02, 6, 0.28, 0.09)]
    p1 = kp.leaves(ring, ('#143d1a', '#5fa53e'), seed=1, rib='#a9c86a', twig='#6b5a44')
    p2 = kp.leaves(ring, ('#17441c', '#6cb046'), seed=2, rib='#a9c86a', twig='#6b5a44')
    dry = kp.leaves(ring, ('#4c4c1c', '#9c9a4a'), seed=3, rib='#c9b46a', twig='#6b5a44')
    F = kp.Plant(NAME, [p1, p2, dry], seed=8, bark='#8f7d6a')
    for x, y, h, r in ((-27, 14, 31, 14.5), (1, 19, 34, 15.5), (28, 14, 30, 14), (-20, -13, 27, 13)):
        kp.lobed(F, x, y, 2.0, h, r, trunk=1.6, m=6, which=(0, 1), low=0.20, fork=0.14, tone=1.20, lean=(0, 1), per=5, leaf=0.72, spread=0.55, size=0.50)
    P, B = Paint(5), Build(T)
    B.cell('pole', P.logs('#8d6f4c', 24, 64, 1), 40, 12)
    B.cell('sack', kp.cloth('#d8c096'), 56, 28)
    B.cell('mate', P.sod('#7d9440', 32, 32), 28, 28)
    x0, y0, r0 = 19.0, -20.0, -6.0
    W = B.frame(x0, y0, r0)
    for u in (-13, 0, 13):
        for v in (-5.5, 5.5):
            px, py, _ = W(u, v, 0)
            B.post(px, py, 10.5, 0.7, 'pole', seg=4, stamp=False)
    for v in (-5.5, 0, 5.5):
        px, py, _ = W(0, v, 0)
        B.box3(px, py, r0, 30, 0.9, 0.9, 'pole', 'pole', z=B.z + 10.0, base=False, stamp=False)
    for k in range(5):
        px, py, _ = W(-11 + 5.5 * k, 1.2 * (-1) ** k, 0)
        F.clump((px, py, B.z + 11.5), 6.4, (0.1, -0.25, 1), 2, 0.95 + 0.08 * (k % 2))
    B.stamp(x0, y0, r0, 28, 12, 9.0)
    kp.turned(B, -6, -29, kp.SACK, 'sack', top='mate')
    kp.turned(B, -15, -31, [(1.05 * r, 0.9 * h) for r, h in kp.SACK], 'sack', top='mate')
    return T.finish(col, a, F, B, tex=256, tree_shade=0.45, ao_radius=9)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
