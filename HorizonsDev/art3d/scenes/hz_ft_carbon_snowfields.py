# -*- coding: ascii -*-
"""Carbon Snowfields (batch KS, FEATURE_HZ_CARBON_SNOWFIELDS; Venus stage 2). Art define
ART_DEF_FEATURE_HZ_CARBON_SNOWFIELDS -> Art/Terrain/Horizons/hz_ft_venus/hz_ft_carbon_snowfields[_v1|_v2].nif
(shared texture hz_ft_venus.dds), fScale 1, static.

Pass 3 (after the game pictures: flat grey flakes in a near-regular grid): drifts of dry-ice snow WITH THICKNESS -
five soft white mounds of very different sizes (from 9 to 30 units long, 3 to 6.5 high), elongated along the
layout's wind, each sitting in a brighter snow patch that fills the hollow round it (denser alpha core), plus smaller
loose patches; a dark rock showing through and two cut blocks of a small quarry beside the biggest drift. Mounds are
slightly emissive so they read white, not grey. The varieties place the drifts in the variety's large mass
(_r12_ft_common.mass), so a field is irregular.

    python scenes\\hz_ft_carbon_snowfields.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
import _r12_ft_common as F  # noqa: E402

NAME = 'hz_ft_carbon_snowfields'
DRIFTS = [(30.0, 13.0, 6.5), (22.0, 10.0, 5.0), (16.0, 8.0, 4.0), (12.0, 7.0, 3.4), (9.0, 6.0, 3.0)]


def build(B, A, v=0):
    rng = np.random.default_rng(71 + 1000 * v)
    pts = F.mass_points(5, 44.0, 72 + 1000 * v, v, lim=70.0)
    for k, (x, y) in enumerate(pts):
        rx, ry, h = DRIFTS[k]
        rot = F.mass_angle(v, x, y, rng, 15.0)
        F.decal(B, A, 'ground', x, y, rx * 1.55 + 8, ry * 1.9 + 8, rot, 'snow', z=2.5 + 0.01 * k)
        F.mound(B, A, 'snow3d', x, y, rx, ry, h, rot, 'drift', seed=700 + k + 1000 * v)
    for k, (x, y) in enumerate(F.mass_points(3, 30.0, 77 + 1000 * v, v, lim=82.0)):
        r = rng.uniform(14, 22)
        F.decal(B, A, 'ground', x, y, r, r * rng.uniform(0.5, 0.8), F.mass_angle(v, x, y, rng, 30.0), 'snow',
                z=2.48 + 0.005 * k)
    x, y = F.place(1, 10.0, 79 + 1000 * v, margin=30.0)[0]
    F.lump(B, A, 'solid', x, y, 7.0, 5.0, 3.0, 10.0 + 60 * v, 'slab', seg=6, seed=750 + v)
    qx, qy = pts[0][0] + 22.0, pts[0][1] - 14.0           # the quarry: two cut blocks beside the biggest drift
    for i, (dx, dy, z0) in enumerate(((0.0, 0.0, -1.0), (3.6, 0.4, -1.0))):
        B.set_frame(qx + dx, qy + dy, 28.0)
        G.box(B, A, 'snow3d', 0, 0, 3.2, 3.2, z0, z0 + 3.4, 'block', 'block', faces='nsewt')
        B.set_frame()


if __name__ == '__main__':
    F.run('venus', NAME, build, sys.argv[1] if len(sys.argv) > 1 else 'quick')
