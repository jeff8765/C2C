# -*- coding: utf-8 -*-
"""Carbonaceous Asteroid (round 9, batch BR; map resource on INNER_SOLAR_SYSTEM plots) - a dark, carbon-rich
rubble pile with the spinning-top shape that Ryugu and Bennu showed.

Parts:
* 'body' (opaque): a spinning top - a diamond profile 60 units wide, 46 high, with a sharp equatorial ridge - at
  z 45, spin axis tilted 46 degrees north (across the game camera's line of sight, so the diamond profile shows), its surface strewn with about thirty boulders (small low-poly rocks pressed
  into it, the biggest 7 units). Very dark grey, matte; the boulders a little paler so the rubble reads. Baked 256
  DXT1, small emissive lift.
* 'glow' (blend): a faint glow disc on the plane under it (z 2.5).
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

KEY = 'carbonaceous_asteroid'
NAME = 'hz_bn_' + KEY
CZ = c.CZ
RW, RH, PEXP = 31.0, 24.0, 1.08


def top():
    m = mk.ellipsoid(1.0, 1.0, 1.0, seg=36, rings=18)
    d = m.v / np.linalg.norm(m.v, axis=1, keepdims=True)
    rxy = np.hypot(d[:, 0], d[:, 1])
    r = 1.0 / ((rxy / RW) ** PEXP + (np.abs(d[:, 2]) / RH) ** PEXP) ** (1 / PEXP)
    m.v = d * r[:, None]
    m.smooth_normals()
    mk.displace(m, 1.4, 1 / 9.0, octaves=4, seed=41)
    return m


def build():
    body = top()
    body.colors((1, 0, 0, 1))
    rng = np.random.RandomState(42)
    bould = []
    idx = rng.choice(len(body.v), 34, replace=False)
    for k, i in enumerate(idx):
        r = rng.uniform(2.0, 4.2) if k else 7.0
        b = c.pebble(r, 100 + k, seg=7, rings=4, squash=(1.0, 0.85, 0.7), disp=0.25)
        c.transform(b, c.R(*rng.uniform(0, 180, 3)), body.v[i] - body.n[i] * r * 0.35)
        b.colors((0, 1, 0, 1))
        bould.append(b)
    m = mk.merge([body] + bould)
    c.transform(m, c.R(-46.0, 12.0, 0.0), (0, 0, CZ))      # review 1: spin axis across the game camera's view so the diamond profile shows
    stops = [(0.0, '#353432'), (0.5, '#43413e'), (0.85, '#504d48'), (1.0, '#5e5953')]   # game pictures 2026-11-16: a touch lighter

    def bouldtint(P, N, n, n2):
        return tk.C('#77716a'), np.zeros(len(P))
    shade = c.rock_shader(stops, seed=41, rim_rgb='#4e4c4a', rim=0.25)

    def shader(S):
        col = shade(S)
        b = S['C'][:, 1]
        return tk.mix(col, tk.ramp(tk.fbm(S['P'], 1 / 2.0, 2, 9), [(0.0, '#5e5852'), (1.0, '#8a837a')]), 0.85 * b)
    mu, img = c.bake_body(m, 256, shader)
    disc = c.c5.atlas(c.flat_disc(40.0, 2.5, seg=24), 0.0, 1.0, 0.0, 1.0)
    fxt = c.radial_rgba(64, '#a8a49c', '#5c5a56', a_max=0.2, power=1.6)
    parts = [nifkit.Part('body', mu, NAME + '.dds', emissive=(0.15, 0.15, 0.15)),
             nifkit.Part('glow', disc, NAME + '_fx.dds', **c.HAZE)]
    return c.finish(KEY, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('size (60 units for a body under 1 km), the boulders (as large as on Ryugu relative to the body, but fewer) and brightness (real albedo about 4 percent, here a dark grey that the sun can model)',
                     'boulders are separate rocks pressed into the surface; their undersides are hidden inside the body',
                     'whether the very dark body reads on the starfield at game zoom, and over the Asteroid Processing Rig (core mine, fScale 0.8)'))


if __name__ == '__main__':
    build()
