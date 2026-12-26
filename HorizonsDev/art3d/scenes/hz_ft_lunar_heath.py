# -*- coding: ascii -*-
"""Lunar Heath (batch KS, FEATURE_HZ_LUNAR_HEATH; Moon stage 2). Art define ART_DEF_FEATURE_HZ_LUNAR_HEATH ->
Art/Terrain/Horizons/hz_ft_moon/hz_ft_lunar_heath[_v1|_v2].nif (shared texture hz_ft_moon.dds), fScale 1, static.

Low heath on grey regolith: soft patches of dark-green moss, bronze sedge and dwarf-shrub cushions with tiny pale
flowers, low cushions and tussocks (at most 3 units) and one stone. The look is unchanged since pass 2 (it read well
in the game); pass 3 gathers the growth into the variety's large mass (_r12_ft_common.mass).

    python scenes\\hz_ft_lunar_heath.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_ft_common as F  # noqa: E402

NAME = 'hz_ft_lunar_heath'


def build(B, A, v=0):
    rng = np.random.default_rng(41 + 1000 * v)
    cells = ['heath_a', 'heath_b', 'heath_c']
    for k, (x, y) in enumerate(F.mass_points(11, 30.0, 44 + 1000 * v, v, lim=78.0)):
        rx = rng.uniform(26, 36)
        F.decal(B, A, 'ground', x, y, rx, rx * rng.uniform(0.6, 0.9), F.mass_angle(v, x, y, rng, 40.0), cells[k % 3],
                z=2.5 + 0.01 * k)
    tops = ['moss', 'sedge', 'shrub', 'moss', 'bronze']
    for k, (x, y) in enumerate(F.mass_points(10, 20.0, 47 + 1000 * v, v, lim=82.0)):
        r = rng.uniform(4.0, 6.5)
        F.lump(B, A, 'solid', x, y, r, r * rng.uniform(0.75, 1.0), rng.uniform(1.8, 3.0), rng.uniform(0, 180),
               tops[k % len(tops)], seg=6, seed=400 + k + 1000 * v)
    x, y = F.place(1, 10.0, 53 + 1000 * v, margin=30.0)[0]
    F.lump(B, A, 'solid', x, y, 5.0, 4.0, 2.6, 30.0, 'rubble', seed=450 + v)


if __name__ == '__main__':
    F.run('moon', NAME, build, sys.argv[1] if len(sys.argv) > 1 else 'quick')
