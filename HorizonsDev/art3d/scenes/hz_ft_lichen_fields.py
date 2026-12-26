# -*- coding: ascii -*-
"""Lichen Fields (batch KS, FEATURE_HZ_LICHEN_FIELDS; Mars stage 2). Art define ART_DEF_FEATURE_HZ_LICHEN_FIELDS ->
Art/Terrain/Horizons/hz_ft_mars/hz_ft_lichen_fields[_v1|_v2].nif (shared texture hz_ft_mars.dds), fScale 1, static.

Biological soil crust: soft patches of rosettes (black-green crust, grey-green, ochre and orange lichen; rust soil
between), low moss / lichen cushions (at most 2.2 units) and two small rocks. The look is unchanged since pass 2
(it read well in the game); pass 3 gathers the patches into the variety's large mass (_r12_ft_common.mass: a SW-NE
band, an arc round a bare middle, two lobes) so the three varieties differ in where the growth lies.

    python scenes\\hz_ft_lichen_fields.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_ft_common as F  # noqa: E402

NAME = 'hz_ft_lichen_fields'


def build(B, A, v=0):
    rng = np.random.default_rng(21 + 1000 * v)
    cells = ['lichen_a', 'lichen_b', 'lichen_c']
    for k, (x, y) in enumerate(F.mass_points(11, 30.0, 14 + 1000 * v, v, lim=78.0)):
        rx = rng.uniform(26, 36)
        F.decal(B, A, 'ground', x, y, rx, rx * rng.uniform(0.6, 0.9), F.mass_angle(v, x, y, rng, 40.0), cells[k % 3],
                z=2.5 + 0.01 * k)
    tops = ['moss', 'moss_grey', 'crust_orange', 'moss', 'moss_grey']
    for k, (x, y) in enumerate(F.mass_points(9, 20.0, 17 + 1000 * v, v, lim=82.0)):
        r = rng.uniform(4.0, 6.5)
        F.lump(B, A, 'solid', x, y, r, r * rng.uniform(0.75, 1.0), rng.uniform(1.6, 2.2), rng.uniform(0, 180),
               tops[k % len(tops)], seg=6, seed=200 + k + 1000 * v)
    for k, (x, y) in enumerate(F.place(2, 80.0, 23 + 1000 * v, margin=24.0)):
        F.lump(B, A, 'solid', x, y, 4.5, 3.5, 2.8, rng.uniform(0, 180), 'rock', seed=230 + k + 1000 * v)


if __name__ == '__main__':
    F.run('mars', NAME, build, sys.argv[1] if len(sys.argv) > 1 else 'quick')
