# -*- coding: utf-8 -*-
"""Minimoon (round 9, batch BR; map resource on CISLUNAR plots) - a small asteroid briefly captured by the Earth.

Parts:
* 'rock' (opaque): one lumpy grey-brown rock 54 x 42 x 36 units, centred at z 45, tilted, with pits and a few bright
  metallic flecks (a metal-rich minimoon is what the Capture Rig wants). Baked 256 DXT1.
* 'loop' (blend, self-lit): its temporary, looping orbit as a DASHED white ring (ellipse 124 x 74, tilted 18
  degrees) round the rock - 18 short camera-facing dashes, each fading at both ends - and a faint pale glow disc on
  the plane (z 2.5) under the rock.
The dashed closed loop is what sets it apart from the other grey bodies (Earth Trojan: an open dashed arc to a
blue dot; live asteroids: many grey rocks, no line).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402

KEY = 'minimoon'
NAME = 'hz_bn_' + KEY
CZ = c.CZ


def build():
    m = c.rock(27.0, 21.0, 18.0, seed=21, seg=32, rings=16, disp=0.13, pits=6, lumps=3)
    c.transform(m, c.R(14.0, -10.0, 28.0), (0, 0, CZ))
    rng = np.random.RandomState(4)
    flecks = [m.v[i] for i in rng.choice(len(m.v), 9, replace=False)]
    mu, img = c.bake_body(m, 256, c.rock_shader([(0.0, '#5d554c'), (0.4, '#766d62'), (0.75, '#8d8477'), (1.0, '#a39a8c')],
                                                seed=21, spots=flecks, spot_rgb='#eef0f4', spot_r=2.2,
                                                rim_rgb='#8890a0', rim=0.25))
    dashes = []
    n = 18
    for k in range(n):
        a0, a1 = 360.0 * k / n, 360.0 * (k + 0.55) / n
        p = c.ellipse_path(62.0, 37.0, 6, closed=False, start=a0, stop=a1)
        p = c.rot_z(c.rot_x(p, 18.0), -20.0) + [0, 0, CZ]
        dashes.append(c.c5.atlas(c.facing_ribbon(p, 3.6), 0.0, 0.5, 0.0, 1.0))
    disc = c.c5.atlas(c.flat_disc(42.0, 2.5, seg=24, ry=34.0), 0.5, 1.0, 0.0, 0.5)
    fx = mk.merge([disc] + dashes)
    fxt = np.zeros((128, 128, 4))
    fxt[:, :64] = c.strip_rgba(64, 128, '#ffffff', '#c8d4e8', core=0.14, halo=0.34, a_core=0.9, a_halo=0.3, fade=0.25)
    fxt[:64, 64:] = c.radial_rgba(64, '#b8c0cc', '#7d8696', a_max=0.22, power=1.6)
    parts = [nifkit.Part('rock', mu, NAME + '.dds', emissive=(0.1, 0.1, 0.1)),
             nifkit.Part('loop', fx, NAME + '_fx.dds', **c.GLOW)]
    return c.finish(KEY, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('size (54 units; real minimoons are a few metres) and the dashed orbit loop, a sign borrowed from the icon',
                     'the loop is a flat ellipse, not the real tangled geocentric path',
                     'whether the dashes read as one loop at game zoom, and how the rock sits over the Capture Rig (core mine, fScale 0.6) below it'))


if __name__ == '__main__':
    build()
