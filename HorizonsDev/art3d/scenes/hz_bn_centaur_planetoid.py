# -*- coding: utf-8 -*-
"""Centaur Planetoid (round 9, batch BR; map resource on OUTER_SOLAR_SYSTEM plots) - an icy body between
Jupiter and Neptune, reddened by tholins, now and then wrapped in a faint coma (like 2060 Chiron).

Parts:
* 'body' (opaque): a reddish-grey icy body 64 units across (slightly oblate, gently lumpy) at (-30, 38, 60), north-west of the improvement's condenser tower, with brighter
  frosty patches. Baked 256 DXT1, small emissive lift.
* 'haze' (blend): a very faint bluish-white haze round it (one camera-facing card, alpha at most 0.18) and a faint
  glow disc on the plane under it.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402

KEY = 'centaur_planetoid'
NAME = 'hz_bn_' + KEY
CZ = 60.0
# game pictures 2026-11-16 (bench r9_pictures2): the body sat on the condenser tower of its improvement and covered
# its top - moved north-west of the tower (tower: about r 12 at the plot centre, top z 49; pods r ~35, low) and up.
C0 = np.array([-30.0, 38.0, CZ])


def build():
    m = c.rock(32.0, 31.0, 28.0, seed=71, seg=32, rings=16, disp=0.06, scale=1 / 18.0, pits=4, pit_d=0.05, lumps=2, lump_h=0.06)
    c.transform(m, c.R(15.0, 0.0, 20.0), C0)

    def frost(P, N, n, n2):
        f = tk.fbm(P, 1 / 16.0, 3, 77)
        return tk.C('#e8e2dc'), tk.smoothstep(0.58, 0.72, f) * 0.85
    mu, img = c.bake_body(m, 256, c.rock_shader([(0.0, '#7a4234'), (0.45, '#91543f'), (0.8, '#a86a52'), (1.0, '#bc8068')],
                                                seed=71, scale=1 / 14.0, patches=frost, rim_rgb='#8a7a80', rim=0.3))
    haze = c.c5.atlas(c.billboard(C0, 110.0, 110.0), 0.0, 0.5, 0.0, 0.5)
    disc = c.c5.atlas(c.flat_disc(40.0, 2.5, seg=24, cx=C0[0], cy=C0[1]), 0.5, 1.0, 0.0, 0.5)
    fx = mk.merge([disc, haze])
    fxt = np.zeros((128, 128, 4))
    fxt[:64, :64] = c.radial_rgba(64, '#eef4ff', '#a8bce0', a_max=0.18, power=1.3, noise=0.3)
    fxt[:64, 64:] = c.radial_rgba(64, '#c8b0a8', '#7a6460', a_max=0.2, power=1.6)
    parts = [nifkit.Part('body', mu, NAME + '.dds', emissive=(0.1, 0.1, 0.1)),
             nifkit.Part('haze', fx, NAME + '_fx.dds', **c.HAZE)]
    return c.finish(KEY, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('size (64 units for a body of tens to a couple of hundred km) and the haze, which real centaurs show only now and then',
                     'the haze is one camera-facing card: from a much lower camera it would show its flat side',
                     'whether the faint haze reads or shows as a grey square over the starfield; how the body sits with the condenser (fScale 0.15, up to z 49) of the Volatile Extraction Rig'))


if __name__ == '__main__':
    build()
