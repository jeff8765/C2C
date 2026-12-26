# -*- coding: utf-8 -*-
"""Cork Oak: a gnarled oak with a wide crown of small dark leaves; the lower trunk freshly stripped and glowing rust-red,
the rest still in thick grey bark; curved slabs of cork stacked beside it, sheep-cropped dry grass."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_cork_oak'
TERRAINS = ['plains', 'scrub']
ZOOM = 1.45


def build(n=768):
    T = kp.ground(NAME, 172, n)
    a = kp.spot(T, 42, 20, 9, cx=0, cy=-2, sy=0.85) * 0.90
    earth = tint(lerp('#8b6a3e', '#a98a54', 0.5 + 0.9 * T.noise(11, 4, 1)), 1 + 0.22 * T.photo('earth', 30) + 0.15 * T.photo('sand', 30))
    grass = tint(lerp('#8a8436', '#b0a452', 0.5 + 0.8 * T.noise(16, 4, 2)), 1 + 0.25 * T.photo('grass', 30))
    col = lerp(earth, grass, sstep(-0.15, 0.3, T.noise(12, 4, 3) + 0.4 * sstep(0.9, 0.3, a)))
    T.H = 0.7 * T.noise(5, 4, 5)
    p1 = kp.sprays(('#2b3c1c', '#8a9e50'), seed=1, nleaf=230, l=0.12, w=0.050, twig='#7a6e60')
    p2 = kp.sprays(('#2f4220', '#97a95a'), seed=2, nleaf=230, l=0.12, w=0.048, twig='#7a6e60')
    F = kp.Plant(NAME, [p1, p2], seed=6, bark='#c9bfb2')
    zb = 17.5                                                                           # up to here the cork is taken

    def bark(z):
        return (0.86, 0.45, 0.28) if z < zb else (0.66, 0.65, 0.63)
    kp.lobed(F, -4, -8, 2.0, 56, 38, trunk=4.8, m=8, which=(0, 1), low=0.60, fork=0.44, tone=1.22, tint=bark, lean=(3, 14), limbtone=0.95, spread=0.60, size=0.40, flat=0.50, cut=zb)
    P, B = Paint(4), Build(T)
    y, x = np.mgrid[0:64, 0:96] / np.array([64, 96]).reshape(2, 1, 1)
    g = sc.ridge(x * 5, y * 7, 1.0, 4, 7)
    B.cell('cork', np.concatenate([tint('#a08d78', 0.70 + 0.75 * g), np.ones((64, 96, 1))], -1), 60, 40)
    B.cell('inner', np.concatenate([tint('#c98a58', 0.92 + 0.16 * sc.fbm(x * 3, y * 20, 1.0, 3, 3)), np.ones((64, 96, 1))], -1), 60, 40)
    for k, (x0, y0, r0) in enumerate(((29, -15, 18), (29.6, -14.4, 26), (28.8, -15.4, 10), (29.4, -14.6, 21), (29.0, -15.0, 15))):
        B.box3(x0, y0, r0, 17, 8.5, 1.3, 'inner', 'cork', z=B.z + 0.2 + 1.55 * k, base=False, stamp=(k == 4))
    W = B.frame(-12.5, -10.0, -62)                                                              # one slab leans on the trunk
    B.poly([W(-6, -3.4, B.z), W(6, -3.4, B.z), W(6, 1.2, B.z + 13), W(-6, 1.2, B.z + 13)], [(0, 1), (1, 1), (1, 0), (0, 0)], 'inner', 1.0, light=(0.4, -0.5, 0.6))
    return T.finish(col, a, F, B, tex=256, tree_shade=0.50, ao_radius=9)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
