# -*- coding: utf-8 -*-
"""Sandalwood: two slender trees with small dull green leaves and dark bark in dry grass on red earth, a neat stack of
golden heartwood billets and an axe block beside them."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_sandalwood'
TERRAINS = ['plains', 'scrub', 'grassland']
ZOOM = 1.45


def build(n=768):
    T = kp.ground(NAME, 183, n)
    a = kp.spot(T, 42, 20, 9, cx=2, cy=-2, sy=0.85) * 0.92
    earth = tint(lerp('#9a5a34', '#bd7a4a', 0.5 + 0.9 * T.noise(11, 4, 1)), 1 + 0.22 * T.photo('earth', 30) + 0.15 * T.photo('sand', 30))
    grass = tint(lerp('#8a8434', '#b3a550', 0.5 + 0.8 * T.noise(16, 4, 2)), 1 + 0.25 * T.photo('grass', 30))
    col = lerp(earth, grass, sstep(0.0, 0.35, T.noise(11, 4, 3) + 0.4 * sstep(0.9, 0.3, a)))
    T.H = 0.7 * T.noise(5, 4, 5)
    p1 = kp.sprays(('#3c4f22', '#a3b45e'), seed=1, nleaf=170, l=0.16, w=0.052, twig='#5a4a3c', reach=0.86)
    p2 = kp.sprays(('#41552a', '#adbb68'), seed=2, nleaf=170, l=0.15, w=0.050, twig='#5a4a3c', reach=0.86, accent='#b0503a', naccent=0.05)
    F = kp.Plant(NAME, [p1, p2], seed=6, bark='#75614f')
    kp.lobed(F, -20, 3, 2.0, 58, 21, trunk=2.3, m=6, which=(0, 1), low=0.48, fork=0.40, tone=1.22, lean=(-2, 5), spread=0.60)
    kp.lobed(F, 17, 13, 2.0, 48, 18, trunk=1.9, m=6, which=(1, 0), low=0.46, fork=0.38, tone=1.22, lean=(2, 4), spread=0.60)
    P, B = Paint(3), Build(T)
    B.cell('wood', P.logs('#d9a550', 48, 96, 1), 60, 24)
    B.cell('cut', kp.cutwood('#efc878', 48, 2, '#c4822e'), 40, 40)
    B.cell('block', P.logs('#6f5a46', 48, 96, 1), 40, 20)
    B.cell('blocktop', kp.cutwood('#c9a878', 48, 5, '#94683c'), 40, 40)
    kp.logs(B, 16, -19, 12, 5, 19, 2.1, 'wood', 'cut', 1.06, layers=3)
    B.post(-15, -23, 4.6, 4.4, 'block', seg=8, top='blocktop')
    B.box3(-14, -22.4, 40, 8.5, 0.8, 0.8, 'wood', 'wood', z=B.z + 5.2, base=False, stamp=False)
    for x, y, r0 in ((-5, -28, 30), (-22, -31, -20), (-9, -33, 75)):
        B.box3(x, y, r0, 6.5, 1.5, 1.2, 'wood', 'wood', base=False)
    return T.finish(col, a, F, B, tex=256, tree_shade=0.48, ao_radius=9)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
