# -*- coding: ascii -*-
"""Temperate Basins (batch KS, FEATURE_HZ_TEMPERATE_BASINS; Venus stage 3). Art define
ART_DEF_FEATURE_HZ_TEMPERATE_BASINS -> Art/Terrain/Horizons/hz_ft_venus/hz_ft_temperate_basins[_v1|_v2].nif (shared
texture hz_ft_venus.dds), fScale 1, static.

A shallow basin: a lake and a pond (decals at z 2.5: dark blue-green water, a pale shore, a green reed rim - a picture
on the ground, never a second water plane over real water), reed tufts on their south shores, patches of crops and
low green shrubs. The look is unchanged since pass 2 (it read well); pass 3 gives each variety its own hand-made
layout following the variety's large mass (v0 a lake along a SW-NE band, v1 water and fields round a bare middle,
v2 two lobes) and more crop cover (the game pictures showed bare bright ground between the Venus decals).

    python scenes\\hz_ft_temperate_basins.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
import _r12_ft_common as F  # noqa: E402

NAME = 'hz_ft_temperate_basins'
LAYOUTS = {   # pools (x, y, rx, ry, rot), crop patches (x, y), shrubs (x, y)
    0: ([(-14.0, -8.0, 48.0, 30.0, 35.0), (56.0, 42.0, 22.0, 16.0, 20.0)],
        [(-66.0, -50.0), (24.0, 30.0), (68.0, 70.0), (-40.0, 26.0), (30.0, -24.0)],
        [(-30.0, -44.0), (6.0, 32.0), (76.0, 50.0), (-70.0, -20.0)]),
    1: ([(-44.0, 40.0, 40.0, 28.0, -45.0), (60.0, 30.0, 20.0, 15.0, 60.0)],
        [(-66.0, -18.0), (0.0, 68.0), (60.0, 66.0), (-34.0, -62.0), (72.0, -4.0)],
        [(-18.0, 70.0), (-74.0, 10.0), (40.0, 50.0), (-56.0, -44.0)]),
    2: ([(-38.0, 38.0, 38.0, 30.0, 10.0), (44.0, -42.0, 28.0, 20.0, -30.0)],
        [(-70.0, 6.0), (-8.0, 66.0), (72.0, -12.0), (18.0, -68.0), (-62.0, 70.0)],
        [(-14.0, 30.0), (-60.0, 56.0), (20.0, -40.0), (64.0, -56.0)]),
}


def build(B, A, v=0):
    rng = np.random.default_rng(81 + 1000 * v)
    pools, crops, shrubs = LAYOUTS[v]
    for k, (x, y, rx, ry, rot) in enumerate(pools):
        F.decal(B, A, 'ground', x, y, rx, ry, rot, 'pool', z=2.55 + 0.02 * k)
    for k, (x, y) in enumerate(crops):
        r = rng.uniform(22, 30)
        F.decal(B, A, 'ground', x, y, r, r * 0.75, rng.uniform(0, 180), 'crops', z=2.5 + 0.005 * k)
    for k, (x, y, rx, ry, rot) in enumerate(pools):        # reed tufts on the shores (south side, toward the camera)
        for a in (200.0, 245.0, 290.0, 330.0)[:4 - 2 * k]:
            t = math.radians(a + rot)
            px, py = x + 0.56 * rx * math.cos(t), y + 0.56 * ry * math.sin(t)
            G.cards(B, A, 'cut', px, py, 6.0, 5.5, 'reed', angles=(-35.0, 35.0), z0=1.5)
    for k, (x, y) in enumerate(shrubs):
        F.lump(B, A, 'solid', x, y, 4.5, 4.0, 3.2, rng.uniform(0, 180), 'crops', seg=6, seed=800 + k + 1000 * v)


if __name__ == '__main__':
    F.run('venus', NAME, build, sys.argv[1] if len(sys.argv) > 1 else 'quick')
