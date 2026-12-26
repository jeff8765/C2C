# -*- coding: utf-8 -*-
"""Ginseng: a patch of low plants, each a whorl of five-fingered bright leaves under a head of red berries, in leaf litter
with ferns; a basket with the forked roots."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_ginseng'
TERRAINS = ['grassland', 'taiga']
ZOOM = 1.45


def build(n=768):
    T = kp.ground(NAME, 216, n)
    a = kp.spot(T, 42, 18, 9, cx=0, cy=0, sy=0.84) * 0.96
    f1, f2, idd = T.cells(4.2, 1, 1.0, bend=1.5)
    leaf = tint(lerp(lerp('#6b4526', '#a8743a', idd), '#8a5a26', 0.3), (0.72 + 0.36 * sstep(0.0, 0.14, f2 - f1)) * (1 + 0.2 * T.photo('earth', 30)))
    moss = tint(lerp('#4e6a24', '#7a9238', 0.5 + 0.9 * T.noise(9, 4, 2)), 1 + 0.3 * T.photo('moss', 30))
    col = lerp(leaf, moss, sstep(0.05, 0.35, T.noise(12, 4, 3) + 0.35 * sstep(0.9, 0.2, a)))
    T.H = 0.7 * T.noise(5, 4, 5) + 0.6 * sstep(0.0, 0.14, f2 - f1)

    def plant(seed):                                            # five stalks with five leaflets each, berries in the middle
        p = kp.Pic(224, seed, '#2f6a24')
        ph = p.rng.random() * 6.28
        for k in range(5):
            b = ph + k * 2 * math.pi / 5 + p.rng.normal(0, 0.08)
            hub = np.array([math.cos(b), math.sin(b)]) * (0.30 + 0.05 * p.rng.random())
            p.line((0, 0), hub, C('#7fa04a'), 0.022)
            for j, da in enumerate((-1.15, 1.15, -0.60, 0.60, 0.0)):
                big = (0.34, 0.34, 0.50, 0.50, 0.58)[j]
                p.leaf(hub[0], hub[1], b + da, big, big * 0.27, '#1f5e22', '#8ccc4c', 0.45 + 0.35 * p.rng.random() + 0.15 * (math.cos(b) * 0.79 - math.sin(b) * 0.61), '#c4dc80')
        return p.done()

    def berries(seed):
        p = kp.Pic(224, seed, '#c0201a')
        for r, m in ((0.62, 13), (0.40, 9), (0.18, 5), (0.0, 1)):
            for k in range(m):
                b = 2 * math.pi * k / m + r * 5
                p.ball(r * math.cos(b), r * math.sin(b), 0.20, '#d8281e')
        return p.done()
    fern = kp.leaves([(0.03, 11, 0.94, 0.10), (0.02, 8, 0.66, 0.085)], ('#2c5e20', '#90be4c'), seed=5, rib='#b8cf7a', kind='lance')
    F = kp.Plant(NAME, [plant(1), plant(2), berries(3), fern], seed=8, bark='#7fa04a')
    rng = np.random.default_rng(12)
    spots = [(-29, 13), (-10, 20), (9, 22), (28, 14), (-20, -3), (0, 4), (18, 0), (34, -6), (-34, -12), (-8, -15), (9, -17)]
    for k, (x, y) in enumerate(spots):
        h, r = 11 + 5 * rng.random(), 10.5 + 2.8 * rng.random()
        F.stem([(x, y, 1.0), (x + 0.4, y, 2.0 + h)], [0.55, 0.42], 4, 1.0)
        F.clump((x + 0.4, y, 1.6 + h), r, (rng.normal(0, 0.10), -0.12 + rng.normal(0, 0.10), 1), k % 2, 0.96 + 0.08 * rng.random(), dome=0.16)
        F.stem([(x + 0.4, y, 2.0 + h), (x + 0.4, y, 6.0 + h)], [0.35, 0.30], 3, 1.0)
        F.clump((x + 0.4, y - 0.3, 7.0 + h), 2.9, (0.15, -0.5, 1), 2, 1.0, dome=0.55)
        F.spots.append((x, y, h + 2, r, 0.95))
    for x, y, r in ((-40, 2, 10), (40, 6, 9), (-20, 27, 9), (22, -28, 8)):
        F.clump((x, y, 4.0), r, (0.05, -0.1, 1), 3, 0.90, dome=0.35)
        F.spots.append((x, y, 6, r, 0.6))
    P, B = Paint(5), Build(T)
    B.cell('basket', kp.weave('#b8935a'), 60, 26)
    B.cell('roots', kp.roots(), 64, 64)
    kp.turned(B, -24, -28, [(1.2 * r, h) for r, h in kp.BASKET], 'basket', seg=12)
    kp.heap(B, -24, -28, 5.2, 2.6, 'roots', z=B.z + 4.4, seg=10, tone=1.15)
    return T.finish(col, a, F, B, tex=256, tree_shade=0.50, ao_radius=7)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
