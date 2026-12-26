# -*- coding: utf-8 -*-
"""Cinchona: two young trees with large glossy red-ribbed leaves and pink flower panicles; quills of the famous red bark
drying on a bamboo rack, a basket of bark in front."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_cinchona'
TERRAINS = ['lush', 'grassland']
ZOOM = 1.45


def build(n=768):
    T = kp.ground(NAME, 194, n)
    a = kp.spot(T, 42, 20, 9, cx=1, cy=-2, sy=0.85) * 0.92
    earth = tint(lerp('#4e3b26', '#6d5534', 0.5 + 0.9 * T.noise(11, 4, 1)), 1 + 0.25 * T.photo('earth', 30) + 0.2 * T.photo('moss', 36))
    grass = tint(lerp('#4f6e24', '#76903a', 0.5 + 0.8 * T.noise(16, 4, 2)), 1 + 0.25 * T.photo('lush', 30))
    col = lerp(earth, grass, sstep(-0.05, 0.3, T.noise(11, 4, 3) + 0.4 * sstep(0.9, 0.3, a)))
    T.H = 0.8 * T.noise(5, 4, 5)

    def panicle(p):
        for k in range(48):
            b, r = p.rng.random() * 6.28, 0.34 * math.sqrt(p.rng.random())
            p.ball(r * math.cos(b), r * math.sin(b), 0.050 + 0.015 * p.rng.random(), '#f08fb4' if k % 3 else '#ffd3e2')
    ring = [(0.36, 9, 0.60, 0.170), (0.20, 7, 0.54, 0.155), (0.05, 5, 0.40, 0.12)]
    def old(p):
        p.leaf(0.34 * math.cos(0.7), 0.34 * math.sin(0.7), 0.7, 0.50, 0.13, '#8a3418', '#d87a3c', 0.6, '#f0b080')
    p1 = kp.leaves(ring, ('#1d5a22', '#80c848'), seed=1, rib='#cfe39a', twig='#6b4a34', extra=old)
    p2 = kp.leaves(ring, ('#216026', '#8ed052'), seed=2, rib='#cfe39a', twig='#6b4a34', extra=panicle)
    F = kp.Plant(NAME, [p1, p2], seed=8, bark='#a08272')

    def bark(z):
        return (0.92, 0.50, 0.34) if 6 < z < 17 else (0.80, 0.78, 0.74)
    kp.lobed(F, -19, 2, 2.0, 56, 23, trunk=2.4, m=6, which=(0, 1), low=0.42, fork=0.36, tone=1.20, tint=bark, lean=(-1, 5), per=5, leaf=0.80, spread=0.58)
    kp.lobed(F, 18, 12, 2.0, 47, 19, trunk=2.0, m=5, which=(1, 0), low=0.42, fork=0.36, tone=1.20, lean=(1, 4), per=5, leaf=0.82, spread=0.56)
    P, B = Paint(5), Build(T)
    B.cell('quills', kp.sticks(72, 144, 15), 104, 52)
    B.cell('heap', kp.sticks(48, 48, 6, seed=3), 32, 32)
    B.cell('cane', P.logs('#c2a45e', 24, 64, 1), 40, 12)
    B.cell('basket', kp.weave('#b08a4c'), 60, 26)
    x0, y0, r0 = 14.0, -20.0, 8.0                                                            # the rack
    W = B.frame(x0, y0, r0)
    for u, v in ((-13, -5), (13, -5), (13, 5), (-13, 5)):
        px, py, _ = W(u, v, 0)
        B.post(px, py, 8.6 if v < 0 else 10.6, 0.55, 'cane', seg=4, stamp=False)
    B.poly([W(-14, -6, B.z + 7.6), W(14, -6, B.z + 7.6), W(14, 6, B.z + 10.2), W(-14, 6, B.z + 10.2)], [(0, 1), (1, 1), (1, 0), (0, 0)], 'quills', 1.05)
    B.box3(*W(0, -6.2, 0)[:2], r0, 29, 0.9, 0.9, 'cane', 'cane', z=B.z + 7.0, base=False, stamp=False)
    B.stamp(x0, y0, r0, 27, 11, 8.0)
    kp.turned(B, -17, -24, kp.BASKET, 'basket')
    kp.heap(B, -17, -24, 4.3, 2.0, 'heap', z=B.z + 4.5)
    return T.finish(col, a, F, B, tex=256, tree_shade=0.48, ao_radius=9)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
