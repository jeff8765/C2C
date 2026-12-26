# -*- coding: utf-8 -*-
"""Camphor: one broad camphor laurel with a dense crown of glossy light green leaves (young ones reddish) on a thick grey
furrowed trunk; sawn billets and a heap of pale chips at its foot."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_camphor'
TERRAINS = ['grassland', 'lush']
ZOOM = 1.45


def build(n=768):
    T = kp.ground(NAME, 161, n)
    a = kp.spot(T, 40, 20, 9, cx=2, cy=-2, sy=0.86) * 0.92
    litter = tint(lerp('#5b4a2c', '#7d6a3c', 0.5 + 0.9 * T.noise(11, 4, 1)), 1 + 0.25 * T.photo('earth', 30) + 0.2 * T.photo('moss', 36))
    grass = tint('#69792a', 1 + 0.25 * T.photo('grass', 30))
    col = lerp(litter, grass, sstep(-0.1, 0.35, T.noise(13, 4, 2) + 0.5 * sstep(0.9, 0.3, a)))
    f1, _, idd = T.cells(2.6, 3)
    chips = kp.spot(T, 11, 5, 3, cx=27, cy=-22, sy=0.75, seed=4)
    col = lerp(col, '#9a8a4a', 0.5 * sstep(0.42, 0.2, f1) * (idd < 0.3))
    col = lerp(col, tint(lerp('#c79f66', '#f0dcae', idd), 0.75 + 0.35 * sstep(0.7, 0.2, f1)), sstep(0.25, 0.7, chips))
    a = np.maximum(a, sstep(0.2, 0.7, chips))
    T.H = 0.7 * T.noise(5, 4, 5) + 3.0 * chips * (0.8 + 0.3 * sstep(0.7, 0.2, f1))
    p1 = kp.sprays(('#2f5f1a', '#b4d858'), seed=1, nleaf=200, l=0.18, w=0.062, twig='#6a5c4a', accent='#c98a48', naccent=0.05)
    p2 = kp.sprays(('#33661c', '#c2e066'), seed=2, nleaf=200, l=0.17, w=0.060, twig='#6a5c4a', accent='#d08a50', naccent=0.08)
    F = kp.Plant(NAME, [p1, p2], seed=3, bark='#a39a8c')
    kp.lobed(F, -6, -2, 2.0, 63, 34, trunk=4.3, m=8, which=(0, 1), low=0.40, fork=0.30, tone=1.22, lean=(0, 7))
    P, B = Paint(3), Build(T)
    B.cell('bark', P.logs('#9c8f7e', 48, 96, 1), 60, 24)
    B.cell('cut', kp.cutwood('#e2bf88', 48, 2, '#c99a62'), 40, 40)
    kp.logs(B, 27, -7, 62, 3, 15, 2.3, 'bark', 'cut', 1.05)
    return T.finish(col, a, F, B, tex=256, tree_shade=0.52, ao_radius=9)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
