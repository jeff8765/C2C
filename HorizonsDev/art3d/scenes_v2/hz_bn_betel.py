# -*- coding: utf-8 -*-
"""Betel: slender areca palms with ringed trunks, feathery crowns and bunches of orange nuts; betel vines with heart-shaped
leaves climb bamboo poles beside them; nuts on a mat."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_betel'
TERRAINS = ['lush', 'grassland']
ZOOM = 1.45


def build(n=768):
    T = kp.ground(NAME, 227, n)
    a = kp.spot(T, 42, 20, 9, cx=0, cy=-2, sy=0.85) * 0.92
    earth = tint(lerp('#5d4428', '#7f6238', 0.5 + 0.9 * T.noise(11, 4, 1)), 1 + 0.25 * T.photo('earth', 30))
    grass = tint(lerp('#4f7022', '#789638', 0.5 + 0.8 * T.noise(16, 4, 2)), 1 + 0.25 * T.photo('lush', 30))
    col = lerp(earth, grass, sstep(-0.05, 0.3, T.noise(11, 4, 3) + 0.4 * sstep(0.9, 0.3, a)))
    T.H = 0.8 * T.noise(5, 4, 5)

    def frond(seed):                                               # feathery palm crown from above: 9 arched ribs with leaflets
        p = kp.Pic(224, seed, '#3a7426')
        for k in range(9):
            b = 2 * math.pi * k / 9 + p.rng.normal(0, 0.10)
            L = 0.86 + 0.12 * p.rng.random()
            d, m = np.array([math.cos(b), math.sin(b)]), np.array([-math.sin(b), math.cos(b)])
            sun = 0.45 + 0.30 * (d[0] * 0.79 - d[1] * 0.61)
            for q in np.linspace(0.16, 0.97, 13):
                for s in (1, -1):
                    l = 0.25 * math.sin(math.pi * min(q * 0.80 + 0.16, 1)) + 0.05
                    e = d * q * L
                    p.leaf(e[0], e[1], b + s * (1.05 - 0.45 * q), l, 0.026, '#22571c', '#9fd052', np.clip(sun + 0.18 * s * (m[0] * 0.79 - m[1] * 0.61) + p.rng.normal(0, 0.1), 0, 1), None, 'lance', 0, 0.6)
            p.line((0, 0), d * L, C('#c2d07a'), 0.018)
        return p.done()

    def nuts(seed):
        p = kp.Pic(224, seed, '#d8741c')
        for k in range(34):
            b, r = p.rng.random() * 6.28, 0.74 * math.sqrt(p.rng.random())
            p.ball(r * math.cos(b), r * math.sin(b), 0.17, '#ee8a24' if k % 4 else '#c9a83a')
        return p.done()
    vine = kp.leaves([(0.42, 8, 0.52, 0.24), (0.16, 6, 0.50, 0.23), (0.0, 3, 0.40, 0.18)], ('#1f6424', '#8fd050'), seed=4, rib='#d3e88e', kind='heart')
    F = kp.Plant(NAME, [kp.frond(seed=1), kp.frond(('#37752a', '#b8e266'), seed=2), nuts(3), vine], seed=5, bark='#b9b09c')

    def rings(z):
        return (0.95, 0.95, 0.92) if math.sin(z * 2.1) > -0.35 else (0.62, 0.60, 0.54)
    for x, y, h, dx in ((-17, 9, 60, -3.0), (4, 19, 53, 2.5), (-31, 21, 45, -2.0)):
        k = 15
        path = [(x + dx * (i / (k - 1.0)) ** 2, y, 0.5 + (h - 8) * i / (k - 1.0)) for i in range(k)]
        F.stem(path, [1.9 if i == 0 else 1.35 for i in range(k)], 6, 1.0, rings)
        t = (x + dx, y)
        F.stem([t + (h - 8,), t + (h - 0.5,)], [1.7, 1.1], 6, 1.0, lambda z: (0.55, 0.80, 0.40))                  # green crownshaft
        kp.crown(F, t[0], t[1], h - 1.5, 22, 0, m=8, up=0.30, droop=0.62, tone=0.92)
        kp.crown(F, t[0], t[1], h - 0.5, 18, 1, m=6, up=0.75, droop=0.35, tone=1.12)
        for b in (-2.3, -0.8, 0.9):
            F.clump((t[0] + 3.0 * math.cos(b), y + 3.0 * math.sin(b), h - 11.0), 3.3, (math.cos(b), math.sin(b), 0.55), 2, 1.0, dome=0.5)
    P, B = Paint(5), Build(T)
    B.cell('cane', P.logs('#c2a85a', 24, 64, 1), 40, 12)
    B.cell('mat', P.planks('#cdb478', 48, 64, 9), 40, 30)
    B.cell('nuts', kp.balls(['#f09a2c', '#e2761c', '#f6b040', '#b9a23a'], '#6b3a14', 64, 60, 0.15), 52, 52)
    for x, y, h in ((17, 0, 36), (28, 8, 40), (38, -2, 34), (30, -15, 32)):
        B.post(x, y, h, 0.6, 'cane', seg=4, stamp=False)
        for i in range(9):
            q, b = (i + 0.5) / 9.0, 2.4 * i
            F.clump((x + 1.5 * math.cos(b), y + 1.5 * math.sin(b) - 0.6, 2.5 + 0.88 * h * q), 4.7 - 1.9 * q, (0.8 * math.cos(b), 0.8 * math.sin(b) - 0.7, 0.75), 3, 0.84 + 0.26 * q, dome=0.30)
        F.spots.append((x, y, h, 5.0, 0.55))
    B.box3(-7, -21, 14, 19, 12, 0.5, 'mat', 'mat', base=False)
    kp.heap(B, -8, -21, 6.6, 4.4, 'nuts', z=B.z + 0.4, tone=1.15)
    return T.finish(col, a, F, B, tex=256, tree_shade=0.42, ao_radius=9)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
