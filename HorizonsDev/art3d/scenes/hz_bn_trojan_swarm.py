# -*- coding: utf-8 -*-
"""Trojan Swarm (round 9, batch BR; map resource on OUTER_SOLAR_SYSTEM plots) - a knot of Jupiter's Trojan
asteroids, dark reddish D- and P-type bodies (the Lucy mission's targets).

Parts:
* 'rocks' (opaque): eleven rounded reddish-brown rocks, 10-34 units, loosely grouped over about 130 units at z
  25-66, different sizes and tilts, one clearly the largest. One baked 256 DXT1 atlas.
Distinct from the live ASTEROIDS feature (many grey rocks filling the plot) by colour, number and grouping.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402

KEY = 'trojan_swarm'
NAME = 'hz_bn_' + KEY
SPOTS = [((4, 2, 46), 12.0), ((-38, 18, 56), 7.5), ((36, 24, 60), 6.5), ((-24, -30, 34), 6.0), ((44, -18, 40), 5.5),
         ((-56, -6, 42), 4.5), ((16, 44, 64), 4.5), ((-10, 40, 30), 4.0), ((60, 22, 30), 3.5), ((-46, 42, 62), 3.5),
         ((26, -44, 52), 4.0)]


def build():
    rng = np.random.RandomState(61)
    ms = []
    for k, (p, r) in enumerate(SPOTS):
        r = r * 1.4                                                # review 1: 7-24 unit rocks read as dots at game zoom
        p = (p[0] * 0.9, p[1] * 0.9, p[2])
        seg, rings = (24, 12) if r > 10 else ((12, 6) if r > 5 else (10, 5))
        m = c.rock(r, r * rng.uniform(0.75, 0.95), r * rng.uniform(0.65, 0.85), seed=60 + k, seg=seg, rings=rings,
                   disp=0.12, scale=1 / (r * 0.9), pits=2 if r > 5 else 0)
        c.transform(m, c.R(*rng.uniform(0, 180, 3)), p)
        ms.append(m)
    m = mk.merge(ms)
    mu, img = c.bake_body(m, 256, c.rock_shader([(0.0, '#5c3022'), (0.45, '#73402c'), (0.8, '#8a5236'), (1.0, '#a06444')],
                                                seed=61, scale=1 / 6.0, fine=1 / 2.5, rim_rgb='#6a4a40', rim=0.25))
    parts = [nifkit.Part('rocks', mu, NAME + '.dds', emissive=(0.12, 0.1, 0.09))]
    return c.finish(KEY, parts, {NAME + '.dds': (img, 'dxt1')},
                    ('eleven bodies packed into one plot (real Trojans lie millions of km apart) and a warmer red than their true dark reddish-brown, so the swarm reads on black and differs from the grey live asteroids',
                     'small rocks have few polygons',
                     'whether the red swarm reads apart from the live ASTEROIDS feature on the same plot (z 31-70, grey), and how it sits with the Trojan Mining Station (core mine, fScale 1.0)'))


if __name__ == '__main__':
    build()
