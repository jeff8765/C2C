# -*- coding: utf-8 -*-
"""Jupiter-Family Comet (round 9, batch BR; map resource on OUTER_SOLAR_SYSTEM plots) - a short-period comet
whose path Jupiter controls; its nucleus shaped after 67P/Churyumov-Gerasimenko (Rosetta, 2014-2016).

Parts:
* 'nucleus' (opaque): two distinct lobes - a big one 36 x 30 x 26 and a small "head" 24 x 21 x 20 - joined by a
  narrow neck at an angle, 66 units end to end, at (-22, 36, 58), north-west of the improvement's condenser tower; grey-dark with paler smooth plains and darker cliffs.
  Baked 256 DXT1, small emissive lift.
* 'activity' (blend, self-lit): three thin bright jets from the neck and the sunward side (ONE camera-facing card
  each, widening outward), a short soft tail (48 units) trailing west-north-west, and a faint glow disc under it.
Differs from the r6 natural wonder Halley (a smooth single peanut with a blue coma): two clear lobes and a sharp
neck, lighter grey, no coma, shorter tail.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402

KEY = 'jupiter_family_comet'
NAME = 'hz_bn_' + KEY
CZ = 58.0
# game pictures 2026-11-16 (bench r9_pictures2): the body sat on the condenser tower of its improvement and covered
# its top - moved north-west of the tower (tower: about r 12 at the plot centre, top z 49; pods r ~35, low) and up.
C0 = np.array([-22.0, 36.0, CZ])
ROT = c.R(10.0, -8.0, 18.0)


def build():
    big = c.rock(18.0, 15.0, 13.0, seed=81, seg=28, rings=14, disp=0.08, scale=1 / 10.0, pits=2, lumps=2)
    big.translate(-14.0, 0.0, -2.0)
    head = c.rock(12.0, 10.5, 10.0, seed=82, seg=24, rings=12, disp=0.08, scale=1 / 8.0, pits=1)
    c.transform(head, c.R(0, -30.0, 0), (13.0, 1.0, 6.0))       # review 1: lobes overlap (were two loose rocks)
    neck_m = c.rock(8.0, 8.5, 7.5, seed=83, seg=16, rings=8, disp=0.05, pits=0)
    neck_m.translate(3.0, 0.5, 3.0)
    m = mk.merge([big, head, neck_m])
    c.transform(m, ROT, C0)
    neck = np.array([3.0, 0.5, 5.5]) @ ROT.T + C0
    mu, img = c.bake_body(m, 256, c.rock_shader([(0.0, '#3e3a36'), (0.45, '#524d48'), (0.8, '#68625b'), (1.0, '#7e776e')],
                                                seed=81, scale=1 / 9.0, rim_rgb='#5a5a60', rim=0.3))
    # jets: from the neck and two sunward points
    sun = c.SUN
    pts = [neck + [0, 0, 4.0], np.array([-18.0, -6.0, 10.0]) @ ROT.T + C0, np.array([16.0, -4.0, 13.0]) @ ROT.T + C0]
    dirs = [c._unitv(sun + [0, 0, 0.6]), c._unitv(sun + [-0.3, -0.2, 0.4]), c._unitv(sun + [0.2, 0.3, 0.7])]
    lens = [30.0, 22.0, 24.0]
    jets = []
    for p, d, L in zip(pts, dirs, lens):
        path = np.array([p + d * L * t for t in np.linspace(0, 1, 6)])
        jets.append(c.c5.atlas(c.facing_ribbon(path, np.linspace(2.5, 12.0, 6)), 0.0, 0.25, 0.0, 1.0))
    a = c.ANTISUN_FLAT
    tpath = np.array([a * 48 * t + C0 + [0, 0, 6 * t] for t in np.linspace(0.05, 1, 9)])
    tail = c.c5.atlas(c.facing_ribbon(tpath, np.linspace(24, 38, 9)), 0.25, 0.5, 0.0, 1.0)
    disc = c.c5.atlas(c.flat_disc(40.0, 2.5, seg=24, ry=30.0, cx=C0[0], cy=C0[1]), 0.5, 1.0, 0.0, 0.5)
    fx = mk.merge([disc, tail] + jets)
    fxt = np.zeros((128, 128, 4))
    fxt[:, :32] = c.strip_rgba(32, 128, '#ffffff', '#dfe8f4', core=0.13, halo=0.3, a_core=0.9, a_halo=0.3, fade=0.04, fade1=0.7, streak=0.3)
    fxt[:, 32:64] = c.strip_rgba(32, 128, '#e4ecf8', '#a8b8d0', core=0.22, halo=0.4, a_core=0.32, a_halo=0.15, fade=0.12, fade1=0.65, streak=0.5, seed=4)
    fxt[:64, 64:] = c.radial_rgba(64, '#b8c0cc', '#707884', a_max=0.2, power=1.6)
    parts = [nifkit.Part('nucleus', mu, NAME + '.dds', emissive=(0.1, 0.1, 0.1)),
             nifkit.Part('activity', fx, NAME + '_fx.dds', **c.GLOW)]
    return c.finish(KEY, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('size (72 units for a 4 km nucleus), the jets and the tail (a Jupiter-family comet is active only near the Sun)',
                     'the tail points west-north-west, away from the game\'s fixed sun, not from the Sol map\'s central Sun',
                     'whether the thin jets read as jets (not as sticks) at game zoom; the comet over the condenser (fScale 0.15, up to z 49) of the Volatile Extraction Rig - the nucleus may cut into its top'))


if __name__ == '__main__':
    build()
