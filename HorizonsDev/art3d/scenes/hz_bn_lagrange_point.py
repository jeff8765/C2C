# -*- coding: utf-8 -*-
"""Lagrange Point (round 9, batch BR; map resource on CISLUNAR plots) - an empty point of balance, marked.

Parts:
* 'beacon' (opaque, lifted by emissive): a small pale-green marker sphere (12 units) at the point, z 40, and a dozen
  tiny reddish-grey dust grains drifting round it (the Kordylewski dust clouds of L4 / L5).
* 'halo' (blend, self-lit): a green halo-orbit loop (ellipse 110 x 60 units, tilted 30 degrees), a fainter second
  loop crossing it (60 x 34, tilted the other way), both ONE camera-facing ribbon with a soft profile, and a soft
  green glow card round the beacon.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402

KEY = 'lagrange_point'
NAME = 'hz_bn_' + KEY
CZ = 40.0


def build():
    loop1 = c.rot_z(c.rot_x(c.ellipse_path(55.0, 30.0, 56), 30.0), 12.0) + [0, 0, CZ]
    loop2 = c.rot_z(c.rot_x(c.ellipse_path(30.0, 17.0, 40), -38.0), -55.0) + [0, 0, CZ]
    r1 = c.c5.atlas(c.facing_ribbon(loop1, 7.0), 0.0, 0.25, 0.0, 1.0)
    r2 = c.c5.atlas(c.facing_ribbon(loop2, 5.0), 0.25, 0.5, 0.0, 1.0)
    glow = c.c5.atlas(c.billboard((0, 0, CZ), 34.0, 34.0), 0.5, 1.0, 0.0, 0.5)
    halo = mk.merge([r1, r2, glow])
    # beacon + grains
    b = mk.sphere(6.0, seg=10, rings=6)
    b.translate(0, 0, CZ)
    c.uv_const(b, 0.25, 0.25)
    grains = []
    rng = np.random.RandomState(11)
    for k in range(12):
        a = rng.uniform(0, 2 * np.pi)
        rr = rng.uniform(16, 44)
        p = np.array([rr * np.cos(a), rr * np.sin(a) * 0.6, CZ + rng.uniform(-14, 14)])
        g = c.pebble(rng.uniform(1.6, 2.8), k, seg=6, rings=3)
        c.transform(g, c.R(*rng.uniform(0, 180, 3)), p)
        c.uv_const(g, 0.75, 0.25)
        grains.append(g)
    solid = mk.merge([b] + grains)
    tex = np.zeros((64, 64, 4))
    tex[:, :32] = c.swatch(64, '#d8ffe0', var=0.03)[:, :32]
    tex[:, 32:] = c.swatch(64, '#9a7a6a', var=0.12, seed=4)[:, 32:]
    fxt = np.zeros((256, 256, 4))
    fxt[:, :64] = c.strip_rgba(64, 256, '#eaffef', '#3fe07a', core=0.10, halo=0.32, a_core=0.9, a_halo=0.35, fade=0.0)
    fxt[:, 64:128] = c.strip_rgba(64, 256, '#d8ffe4', '#30c868', core=0.10, halo=0.30, a_core=0.6, a_halo=0.22, fade=0.0)
    fxt[:128, 128:] = c.radial_rgba(128, '#c8ffd8', '#2fd070', a_max=0.55, power=2.2)
    parts = [nifkit.Part('beacon', solid, NAME + '.dds', emissive=(0.45, 0.45, 0.45)),
             nifkit.Part('halo', halo, NAME + '_fx.dds', **c.GLOW)]
    return c.finish(KEY, parts, {NAME + '.dds': (tex, 'dxt1'), NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('a point of balance has nothing to see: the marker sphere, the green halo-orbit loops and the dust grains are all signs, sized to read at game zoom',
                     'the loops are drawn as flat camera-facing ribbons, so their crossings and far sides do not hide behind each other',
                     'whether the green loops read over the starfield and against the Starbase (fScale 0.2) of the Lagrange Depot; whether the tiny grains vanish (they may, harmlessly)'))


if __name__ == '__main__':
    build()
