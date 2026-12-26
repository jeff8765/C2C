# -*- coding: ascii -*-
"""Thaw Fields (batch KS, FEATURE_HZ_THAW_FIELDS; Mars stage 1). Art define ART_DEF_FEATURE_HZ_THAW_FIELDS ->
Art/Terrain/Horizons/hz_ft_mars/hz_ft_thaw_fields[_v1|_v2].nif (shared texture hz_ft_mars.dds), fScale 1, static.

Pass 3 (after the game pictures: one blotch shape repeated as a leopard-spot pattern): every layout mixes FOUR
shapes - one or two larger brine pools with a pale salt rim, three or four long wet streaks running along the
layout's main direction, seeps of very different sizes and proportions (two textures), and frost in the shade of
three small rocks. The three varieties put their masses in different places (_r12_ft_common.mass: a SW-NE band, an
arc round a bare middle, two lobes), so neighbouring plots do not repeat. Decals at z 2.5-2.65; at most 3.5 high.

    python scenes\\hz_ft_thaw_fields.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_ft_common as F  # noqa: E402

NAME = 'hz_ft_thaw_fields'


def build(B, A, v=0):
    rng = np.random.default_rng(12 + 1000 * v)
    for k, (x, y) in enumerate(F.mass_points(2, 70.0, 30 + 1000 * v, v, lim=58.0)):
        rx = rng.uniform(26, 36)
        F.decal(B, A, 'ground', x, y, rx, rx * rng.uniform(0.6, 0.85), F.mass_angle(v, x, y, rng), 'bigpool',
                z=2.62 + 0.01 * k)
    for k, (x, y) in enumerate(F.mass_points(4, 40.0, 40 + 1000 * v, v, lim=70.0)):
        L = rng.uniform(36, 56)
        F.decal(B, A, 'ground', x, y, L, L * rng.uniform(0.34, 0.44), F.mass_angle(v, x, y, rng, 15.0), 'streak',
                z=2.56 + 0.01 * k)
    sizes = [11.0, 15.0, 21.0, 28.0]
    for k, (x, y) in enumerate(F.mass_points(8, 24.0, 4 + 1000 * v, v, lim=80.0)):
        rx = sizes[k % 4] * rng.uniform(0.85, 1.2)
        F.decal(B, A, 'ground', x, y, rx, rx * rng.uniform(0.45, 0.9), F.mass_angle(v, x, y, rng, 60.0),
                'seep_a' if k % 3 == 0 else 'seep_b', z=2.5 + 0.005 * k)
    for k, (x, y) in enumerate(F.mass_points(3, 60.0, 9 + 1000 * v, v, lim=70.0)):
        F.lump(B, A, 'solid', x, y, rng.uniform(4.0, 6.0), rng.uniform(3.0, 4.5), rng.uniform(2.6, 3.5),
               rng.uniform(0, 180), 'rock', seed=70 + k + 1000 * v)
        # frost lies in the rock's shade: north-west of it (the game's sun stands east-south-east)
        F.decal(B, A, 'ground', x - 8.0, y + 7.0, rng.uniform(12, 16), rng.uniform(5, 7), 40 + rng.uniform(-15, 15),
                'frost', z=2.7)


if __name__ == '__main__':
    F.run('mars', NAME, build, sys.argv[1] if len(sys.argv) > 1 else 'quick')
