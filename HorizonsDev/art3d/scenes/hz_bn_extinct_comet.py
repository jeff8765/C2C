# -*- coding: utf-8 -*-
"""Extinct Comet (round 9, batch BR; map resource on INNER_SOLAR_SYSTEM plots) - a comet nucleus whose ices are
spent: a dark, dead rock under a crust (like 3200 Phaethon, the parent of the Geminids).

Parts:
* 'nucleus' (opaque): a dark elongated, somewhat flattened nucleus 70 x 34 x 28 units at z 45, matte coal-black-brown
  with two pale scars (old vents / fresh breaks). Baked 256 DXT1; small emissive lift so its night side reads.
* 'dust' (blend): a very faint grey-brown dust wisp trailing west-north-west (away from the game's sun), one
  camera-facing ribbon at most alpha 0.25, and a faint glow disc on the plane under it.
No jets, no blue coma (that is the live comet, Halley); no diamond shape (the carbonaceous asteroid).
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

KEY = 'extinct_comet'
NAME = 'hz_bn_' + KEY
CZ = c.CZ
ROT = c.R(8.0, -12.0, -24.0)


def build():
    m = c.rock(35.0, 17.0, 14.0, seed=31, seg=36, rings=16, disp=0.14, scale=1 / 14.0, pits=4, lumps=2, lump_h=0.12)
    m.v[:, 1] *= 1 + 0.18 * np.tanh(m.v[:, 0] / 18.0)              # one end broader
    m.smooth_normals()
    c.transform(m, ROT, (0, 0, CZ))
    a1 = np.array([10.0, 0.0, 12.0]) @ ROT.T + [0, 0, CZ]
    a2 = np.array([-18.0, -8.0, 9.0]) @ ROT.T + [0, 0, CZ]

    def scars(P, N, n, n2):
        w = np.zeros(len(P))
        for a, L in ((a1, 4.5), (a2, 3.5)):
            d = np.linalg.norm(P - a, axis=1)
            w = np.maximum(w, np.exp(-(d / L) ** 2) * (0.4 + 0.6 * n2))
        return tk.C('#b9ae9c'), np.clip(w, 0, 0.9)
    mu, img = c.bake_body(m, 256, c.rock_shader([(0.0, '#29241f'), (0.45, '#38312a'), (0.8, '#4a4138'), (1.0, '#5c5246')],
                                                seed=31, patches=scars, rim_rgb='#5a5450', rim=0.3))
    d = c.ANTISUN_FLAT
    path = np.array([d * 26 * t + [0, 0, CZ + 4 * t] for t in np.linspace(0, 1, 2)])
    path = np.array([p for p in np.linspace(path[0], d * 86 + [0, 0, CZ + 8], 10)])
    wisp = c.c5.atlas(c.facing_ribbon(path, np.linspace(20, 36, 10)), 0.0, 0.5, 0.0, 1.0)
    disc = c.c5.atlas(c.flat_disc(40.0, 2.5, seg=24, ry=30.0), 0.5, 1.0, 0.0, 0.5)
    fx = mk.merge([disc, wisp])
    fxt = np.zeros((128, 128, 4))
    fxt[:, :64] = c.strip_rgba(64, 128, '#a89c8c', '#6e6458', core=0.2, halo=0.38, a_core=0.22, a_halo=0.12, fade=0.15, fade1=0.6, streak=0.5)
    fxt[:64, 64:] = c.radial_rgba(64, '#b0aaa2', '#6c665e', a_max=0.2, power=1.6)
    parts = [nifkit.Part('nucleus', mu, NAME + '.dds', emissive=(0.06, 0.06, 0.06)),
             nifkit.Part('dust', fx, NAME + '_fx.dds', **c.HAZE)]
    return c.finish(KEY, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('size (70 units for a body of a few km) and brightness: lifted from a real albedo near 4 percent to a dark brown-grey so the sun can model it against black',
                     'the dust wisp points west-north-west (away from the game sun), not away from the Sol map\'s central Sun',
                     'whether the dark nucleus reads on the starfield at game zoom (Halley\'s similar nucleus did in the r6 frames), and over the Asteroid Processing Rig (core mine, fScale 0.8)'))


if __name__ == '__main__':
    build()
