# -*- coding: ascii -*-
"""Cooling Crust (batch KS, FEATURE_HZ_COOLING_CRUST; Venus stage 1). Art define ART_DEF_FEATURE_HZ_COOLING_CRUST ->
Art/Terrain/Horizons/hz_ft_venus/hz_ft_cooling_crust[_v1|_v2].nif (shared texture hz_ft_venus.dds), fScale 1, static.

Cooling basalt: soft patches of dark cracked crust whose seams glow orange in a dull-red halo (the crust patches are
drawn in the emissive part, so dark texels stay dark and the seams shine), four lighter low slabs, two steam wisps.
The look is unchanged since pass 2 (it read well); pass 3 covers more of the plot (the game pictures showed bare
bright ground between the Venus decals) and gathers the patches into the variety's large mass.

    python scenes\\hz_ft_cooling_crust.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
import _r12_ft_common as F  # noqa: E402

NAME = 'hz_ft_cooling_crust'


def build(B, A, v=0):
    rng = np.random.default_rng(61 + 1000 * v)
    pts = F.mass_points(13, 28.0, 62 + 1000 * v, v, lim=80.0)
    for k, (x, y) in enumerate(pts):
        rx = rng.uniform(30, 42)
        F.decal(B, A, 'glow', x, y, rx, rx * rng.uniform(0.7, 0.95), F.mass_angle(v, x, y, rng, 40.0), 'crust',
                z=2.5 + 0.01 * k)
    for k, (x, y) in enumerate(F.mass_points(4, 40.0, 66 + 1000 * v, v, lim=74.0)):
        F.lump(B, A, 'solid', x, y, rng.uniform(9, 13), rng.uniform(6, 9), rng.uniform(1.8, 2.4), rng.uniform(0, 180),
               'slab', seg=6, mid=0.75, seed=600 + k + 1000 * v, amp=0.25)
    for k in range(2):
        x, y = pts[k]
        G.cards(B, A, 'steam', x + 4.0, y - 3.0, 12.0, 13.0, 'steam', angles=(-30.0, 40.0), z0=1.5, up=0.4)


if __name__ == '__main__':
    F.run('venus', NAME, build, sys.argv[1] if len(sys.argv) > 1 else 'quick')
