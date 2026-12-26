# -*- coding: utf-8 -*-
"""Earth Trojan (round 9, batch BR; map resource on INNER_SOLAR_SYSTEM plots) - a stony asteroid that shares the
Earth's orbit, 60 degrees ahead of or behind it (like 2010 TK7 and 2020 XL5).

Parts:
* 'rock' (opaque): a rounded grey stony asteroid 50 x 44 x 40 units at z 45, paler and smoother than the other
  bodies, with a faint blue-white tint on its night side (earthshine, the icon's rim light). Baked 256 DXT1.
* 'orbit' (blend, self-lit): an OPEN dashed arc (the shared orbit) running from the rock westward to a small blue
  point - the Earth, far off on the same path - 9 camera-facing dashes; a blue glow card round the point; a faint
  glow disc on the plane under the rock.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402

KEY = 'earth_trojan'
NAME = 'hz_bn_' + KEY
CZ = c.CZ
EARTH = np.array([-74.0, 30.0, CZ + 4.0])


def build():
    m = c.rock(25.0, 22.0, 20.0, seed=51, seg=32, rings=16, disp=0.09, scale=1 / 16.0, pits=5, pit_d=0.06)
    c.transform(m, c.R(10.0, 15.0, 40.0), (6.0, -4.0, CZ))
    mu, img = c.bake_body(m, 256, c.rock_shader([(0.0, '#77726a'), (0.45, '#8c867c'), (0.8, '#a39d92'), (1.0, '#b8b2a6')],
                                                seed=51, rim_rgb='#a8c4f0', rim=0.55))
    # dashed arc from the rock to the Earth point
    t = np.linspace(0.0, 1.0, 120)
    a = np.array([6.0, -4.0, CZ])
    b = EARTH
    mid = (a + b) / 2 + np.array([4.0, -26.0, 6.0])
    curve = (1 - t)[:, None] ** 2 * a + 2 * ((1 - t) * t)[:, None] * mid + (t ** 2)[:, None] * b
    dashes = []
    n = 9
    for k in range(n):
        s0, s1 = 0.24 + 0.68 * k / n, 0.24 + 0.68 * (k + 0.55) / n
        seg = curve[(t >= s0) & (t <= s1)]
        dashes.append(c.c5.atlas(c.facing_ribbon(seg, 3.4), 0.0, 0.5, 0.0, 1.0))
    earth = c.c5.atlas(c.billboard(EARTH, 20.0, 20.0), 0.5, 1.0, 0.0, 0.5)
    disc = c.c5.atlas(c.flat_disc(36.0, 2.5, seg=24, cx=6.0, cy=-4.0), 0.5, 1.0, 0.5, 1.0)
    fx = mk.merge([disc] + dashes + [earth])
    fxt = np.zeros((128, 128, 4))
    fxt[:, :64] = c.strip_rgba(64, 128, '#f2f6ff', '#a8c0e8', core=0.14, halo=0.34, a_core=0.85, a_halo=0.28, fade=0.25)
    e = c.radial_rgba(64, '#d8ecff', '#2f6fe0', a_max=1.0, power=1.0, ring=None)
    yy, xx = (np.mgrid[0:64, 0:64] + 0.5) / 64 * 2 - 1
    r = np.hypot(xx, yy)
    e[..., 3] = np.clip(np.where(r < 0.32, 1.0, 0.0) + 0.45 * np.clip(1 - r, 0, 1) ** 2, 0, 1)
    e[..., :3] = np.where((r < 0.32)[..., None], np.array([0.30, 0.55, 0.95]), e[..., :3])
    fxt[:64, 64:] = e
    fxt[64:, 64:] = c.radial_rgba(64, '#b8bcc4', '#70747c', a_max=0.2, power=1.6)
    parts = [nifkit.Part('rock', mu, NAME + '.dds', emissive=(0.1, 0.1, 0.1)),
             nifkit.Part('orbit', fx, NAME + '_fx.dds', **c.GLOW)]
    return c.finish(KEY, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('size (50 units for a body of a few hundred metres to a kilometre); the Earth shown as a small blue point on the same orbit inside the plot (in truth it is 150 million km away), after the icon',
                     'the dashed arc is a sign, not the real tadpole path',
                     'whether the blue point and the dashes read at game zoom without looking like a unit marker; the rock over the Asteroid Processing Rig (core mine, fScale 0.8)'))


if __name__ == '__main__':
    build()
