# -*- coding: utf-8 -*-
"""Gravitational Focus (round 9, batch BR; map resource on TRANSNEPTUNIAN_SPACE plots) - the region beyond about
550 AU where the Sun's gravity bends distant light to a focus (Eshleman 1979; Maccone's FOCAL studies).

Parts (all blend, self-lit, under 100 triangles):
* the Einstein ring: a thin warm-white ring 60 units across centred at z 45, ONE camera-facing-ish ribbon round a
  circle whose plane is perpendicular to the focal line (so the ring shows as a wide ellipse);
* a soft dark disc filling the ring (alpha 0.5), dimming the stars behind it - the "dark disc" of the icon;
* the focal line: a faint straight line of light 150 units long through the ring's centre, fading at both ends.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402

KEY = 'gravitational_focus'
NAME = 'hz_bn_' + KEY
CZ = 45.0
LINE = c._unitv([0.80, -0.45, 0.36])                # the focal axis: chosen so the ring shows as a 0.6 ellipse


def build():
    ctr = np.array([0.0, 0.0, CZ])
    e1 = c._unitv(np.cross(LINE, [0.0, 0.0, 1.0]))
    e2 = np.cross(LINE, e1)
    t = np.radians(np.linspace(0, 360, 65))
    ring_path = ctr + 30.0 * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2)
    ring = c.facing_ribbon(ring_path, 6.0, view=LINE)                 # lies in the ring plane
    ring.n = np.tile(c.VIEW, (len(ring.v), 1))
    ring = c.c5.atlas(ring, 0.0, 0.25, 0.0, 1.0)
    # dark disc: a fan in the ring plane, uv radial
    seg = 32
    a = np.radians(np.linspace(0, 360, seg, endpoint=False))
    v = np.vstack([ctr, ctr + 28.0 * (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2)])
    f = np.array([(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)])
    uv = np.vstack([[0.5, 0.5], np.stack([0.5 + 0.5 * np.cos(a), 0.5 + 0.5 * np.sin(a)], 1)])
    disc = mk.Mesh(v, f, uv=uv, n=np.tile(c.VIEW, (len(v), 1)))
    disc = c.c5.atlas(disc, 0.5, 1.0, 0.0, 0.5)
    path = np.array([ctr + LINE * s for s in np.linspace(-75, 75, 12)])
    line = c.c5.atlas(c.facing_ribbon(path, 5.0), 0.25, 0.5, 0.0, 1.0)
    fx = mk.merge([disc, line, ring])
    fxt = np.zeros((256, 256, 4))
    fxt[:, :64] = c.strip_rgba(64, 256, '#fffaf0', '#f0c878', core=0.12, halo=0.34, a_core=0.95, a_halo=0.35, fade=0.0)
    fxt[:, 64:128] = c.strip_rgba(64, 256, '#fff4dc', '#e8c890', core=0.12, halo=0.32, a_core=0.6, a_halo=0.2, fade=0.3)
    yy, xx = (np.mgrid[0:128, 0:128] + 0.5) / 128 * 2 - 1
    r = np.hypot(xx, yy)
    dd = np.zeros((128, 128, 4))
    dd[..., 3] = 0.5 * np.clip((1.0 - r) / 0.25, 0, 1)
    fxt[:128, 128:] = dd
    parts = [nifkit.Part('focus', fx, NAME + '_fx.dds', **c.GLOW)]
    return c.finish(KEY, parts, {NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('the focus is a place, not a thing: the Einstein ring (which a probe there would see round the Sun) and the focal line are signs, after the icon',
                     'the ring is perpendicular to the focal line, so it shows as an ellipse; the dark disc is a translucent darkening, not black',
                     'whether the dark translucent disc reads (it may simply dim the stars, or look like a smudge over a unit); the ring over the Focal Station (soltown, fScale 0.6)'))


if __name__ == '__main__':
    build()
