# -*- coding: utf-8 -*-
"""Scattered-Disc Object (round 9, batch BR; map resource on TRANSNEPTUNIAN_SPACE plots) - a pale icy dwarf
planet on a stretched, tilted orbit far beyond Neptune (like Eris).

Parts:
* 'body' (opaque): a pale grey-white sphere 60 units across at (-30, 38, 60), north-west of the improvement's condenser tower with soft brighter frost patches and one darker
  tilted band. Baked 256 DXT1.
* 'glow' (blend): a faint pale glow disc on the plane under it (z 2.5).
The only near-white round body of the batch; the live sednoid feature is a flat ice sheet at z 9-17.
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

KEY = 'scattered_disc_object'
NAME = 'hz_bn_' + KEY
CZ = 60.0
# game pictures 2026-11-16 (bench r9_pictures2): the body sat on the condenser tower of its improvement and covered
# its top - moved north-west of the tower (tower: about r 12 at the plot centre, top z 49; pods r ~35, low) and up.
C0 = np.array([-30.0, 38.0, CZ])
AX = c._unitv([0.3, -0.2, 1.0])


def build():
    m = c.rock(30.0, 30.0, 29.0, seed=91, seg=28, rings=14, disp=0.025, scale=1 / 20.0, pits=3, pit_d=0.04)
    m.translate(*C0)

    def band(P, N, n, n2):
        q = (P - C0) @ AX / 30.0
        w = np.exp(-((q + 0.15 + 0.08 * (n - 0.5)) / 0.16) ** 2) * 0.55
        frost = tk.smoothstep(0.55, 0.7, tk.fbm(P, 1 / 14.0, 3, 95))
        rgb = np.where((frost > w)[:, None], tk.C('#ffffff'), tk.C('#8a8c94'))
        return rgb, np.maximum(w, frost * 0.7)
    mu, img = c.bake_body(m, 256, c.rock_shader([(0.0, '#a8aab0'), (0.5, '#bec0c6'), (0.85, '#d2d4d8'), (1.0, '#e0e2e6')],
                                                seed=91, scale=1 / 16.0, patches=band, rim_rgb='#a0a8c0', rim=0.3))
    disc = c.c5.atlas(c.flat_disc(40.0, 2.5, seg=24, cx=C0[0], cy=C0[1]), 0.0, 1.0, 0.0, 1.0)
    fxt = c.radial_rgba(64, '#d8dce4', '#8890a0', a_max=0.22, power=1.6)
    parts = [nifkit.Part('body', mu, NAME + '.dds', emissive=(0.06, 0.06, 0.06)),
             nifkit.Part('glow', disc, NAME + '_fx.dds', **c.HAZE)]
    return c.finish(KEY, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('size (60 units for a world over 2,000 km across would be tiny, but a resource must stay small) and brightness (Eris is among the most reflective bodies known)',
                     'a plain sphere with painted frost and a band; no moon (Eris has Dysnomia)',
                     'whether the pale sphere reads apart from units and the condenser (fScale 0.2, up to z 65) of the Ice Dwarf Station, which it may intersect'))


if __name__ == '__main__':
    build()
