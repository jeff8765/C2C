# -*- coding: utf-8 -*-
"""Low-Energy Corridor (round 9, batch BR; map resource on OUTER_SOLAR_SYSTEM plots) - a crossing of the
Interplanetary Transport Network's tubes, where a craft can change course for almost no fuel.

Parts:
* 'tubes' (blend, self-lit): three soft cyan ribbons of light (ONE camera-facing ribbon each, soft profile, wider
  at the ends, fading out at both ends) curving through the plot at z 30-56 and crossing at one point (z 42), plus a
  bright star-shaped node card at the crossing.
* 'pod' (opaque, lifted by emissive): a small cargo pod (orange body, 8 units) riding one of the tubes.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402

KEY = 'low_energy_corridor'
NAME = 'hz_bn_' + KEY
X = np.array([0.0, 0.0, 42.0])


def bez(p0, p1, p2, p3, n=26):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def tube(a_deg, bend, z0, z1, L=82.0):
    d = np.array([np.cos(np.radians(a_deg)), np.sin(np.radians(a_deg)), 0.0])
    s = np.array([-d[1], d[0], 0.0])
    p0 = X + (-L) * d + bend * s + [0, 0, z0 - X[2]]
    p3 = X + L * d - bend * s + [0, 0, z1 - X[2]]
    p1 = X - 0.45 * L * d + 1.4 * bend * s
    p2 = X + 0.45 * L * d - 1.4 * bend * s
    return bez(p0, p1, p2, p3)


def build():
    paths = [tube(8.0, 14.0, 30.0, 54.0), tube(68.0, -12.0, 52.0, 32.0), tube(-52.0, 10.0, 36.0, 56.0, L=76.0)]
    ribs = []
    for k, p in enumerate(paths):
        t = np.linspace(0, 1, len(p))
        w = 9.0 + 6.0 * np.abs(2 * t - 1) ** 1.2                    # 9 at the crossing, 15 at the ends
        ribs.append(c.c5.atlas(c.facing_ribbon(p, w), 0.0 + 0.25 * k, 0.25 + 0.25 * k, 0.0, 1.0))
    node = c.c5.atlas(c.billboard(X, 30.0, 30.0), 0.75, 1.0, 0.0, 0.25)
    fx = mk.merge(ribs + [node])
    # cargo pod on tube 0 at t = 0.28
    p = paths[0]
    i = 7
    tdir = p[i + 1] - p[i - 1]
    pod = mk.merge([c.uv_into(mk.cylinder(2.4, 7.0, seg=8, z0=-3.5), (0.05, 0.45, 0.05, 0.95), 'y'),
                    c.uv_into(mk.cylinder(1.4, 1.6, seg=6, r_top=2.2, z0=-5.1), (0.55, 0.95, 0.05, 0.95), 'y')])
    c.c5.align_z_to(pod, tdir)
    pod.translate(*p[i])
    tex = np.zeros((32, 32, 4))
    tex[:, :16] = c.swatch(32, '#e8873a', var=0.08)[:, :16]
    tex[:, 16:] = c.swatch(32, '#9fe8ff', var=0.02)[:, 16:]
    fxt = np.zeros((256, 256, 4))
    for k in range(3):
        fxt[:, 64 * k:64 * (k + 1)] = c.strip_rgba(64, 256, '#e6feff', '#38c8e0', core=0.11, halo=0.34, a_core=0.62,
                                                   a_halo=0.3, fade=0.22, streak=0.35, seed=k + 3)
    star = c.radial_rgba(64, '#ffffff', '#7ae8ff', a_max=0.95, power=3.0)
    yy, xx = (np.mgrid[0:64, 0:64] + 0.5) / 64 * 2 - 1
    spikes = np.exp(-(xx / 0.06) ** 2) * np.clip(1 - np.abs(yy), 0, 1) ** 2 + np.exp(-(yy / 0.06) ** 2) * np.clip(1 - np.abs(xx), 0, 1) ** 2
    star[..., 3] = np.clip(star[..., 3] + 0.8 * spikes, 0, 1)
    fxt[:64, 192:] = star
    parts = [nifkit.Part('pod', pod, NAME + '.dds', emissive=(0.3, 0.3, 0.3)),
             nifkit.Part('tubes', fx, NAME + '_fx.dds', **c.GLOW)]
    return c.finish(KEY, parts, {NAME + '.dds': (tex, 'dxt1'), NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('the tubes are invisible in reality (they are bundles of trajectories): drawn as glowing cyan ribbons, after the icon',
                     'three tubes crossing at one point; flat camera-facing ribbons, so from a lower camera they thin',
                     'whether the tubes read as light (not as pipes) over the starfield; how they sit with the lighthouse (fScale 0.6) of the Corridor Beacon, which stands north of the centre'))


if __name__ == '__main__':
    build()
