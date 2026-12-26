# -*- coding: utf-8 -*-
"""Geostationary Arc (round 9, batch BR; map resource on ORBIT plots) - a short stretch of the belt of
geostationary satellites above the Earth.

Parts:
* 'sats' (opaque): four small communication satellites spaced along the arc, each a gold-foil box bus with two
  blue solar wings along the arc (about 18 units tip to tip) and a small white dish pointing down at the Earth.
  Texture: a 128 swatch atlas (gold foil, blue cells, white), DXT1.
* 'arc' (blend, self-lit): the arc itself, ONE camera-facing ribbon about 150 units long that bows upward
  (z 34 -> 52 -> 34) and slightly north, soft white-cyan core with a halo, fading out at both ends; and a faint blue
  glow disc on the plane (z 2.5, radius 55) - the Earth below, and the cue that places the arc over its plot.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402

KEY = 'geostationary_arc'
NAME = 'hz_bn_' + KEY
HALF = 76.0


def arc_point(x):
    s = 1 - (x / HALF) ** 2
    return np.array([x, -6.0 + 12.0 * s, 34.0 + 18.0 * s])


# atlas swatches (128 px): gold top-left, blue cells top-right, white bottom-left, grey bottom-right
GOLD, CELLS, WHITE, GREY = (0.02, 0.48, 0.02, 0.48), (0.52, 0.98, 0.02, 0.48), (0.02, 0.48, 0.52, 0.98), (0.52, 0.98, 0.52, 0.98)


def satellite(seed):
    bus = mk.box(6.0, 5.0, 5.0, z0=-2.5)
    c.uv_into(bus, GOLD, 'y')
    parts = [bus]
    for sgn in (-1, 1):
        boom = mk.box(1.4, 0.6, 0.6, z0=-0.3)
        boom.translate(sgn * 3.7, 0, 0)
        c.uv_into(boom, GREY)
        wing = mk.box(5.8, 4.4, 0.5, z0=-0.25)
        wing.translate(sgn * (4.4 + 2.9), 0, 0)
        c.uv_into(wing, CELLS)
        parts += [boom, wing]
    dish = mk.cone(2.2, 1.6, seg=8, z0=0.0)
    dish.v[:, 2] *= -1
    dish.f = dish.f[:, ::-1].copy()
    dish.translate(0, -1.0, -2.5)
    dish.smooth_normals()
    c.uv_into(dish, WHITE)
    parts.append(dish)
    return mk.merge(parts)


def build():
    xs = np.linspace(-HALF, HALF, 33)
    path = np.array([arc_point(x) for x in xs])
    arc = c.facing_ribbon(path, 10.0)
    arc = c5atlas(arc, (0.0, 0.5, 0.0, 1.0))
    glow = c.flat_disc(55.0, 2.5, seg=28)
    glow = c5atlas(glow, (0.5, 1.0, 0.0, 0.5))
    fx = mk.merge([glow, arc])                                     # file order: plane first (far), then arc
    sats = []
    for k, x in enumerate((-50.0, -17.0, 17.0, 50.0)):
        p = arc_point(x)
        t = arc_point(x + 0.5) - arc_point(x - 0.5)
        yaw = np.degrees(np.arctan2(t[1], t[0]))
        pitch = -np.degrees(np.arctan2(t[2], np.hypot(t[0], t[1])))
        s = satellite(k)
        c.transform(s, c.R(rx=-35.0 + 8 * k, ry=pitch, rz=yaw), p + np.array([0, 0, 0.5]))
        sats.append(s)
    sats = mk.merge(sats)
    # textures
    tex = np.zeros((128, 128, 4))
    tex[:64, :64] = c.swatch(64, '#d9a640', var=0.25, seed=2, scale=0.35)          # crinkled gold foil
    tex[:64, 64:] = c.swatch(64, '#2c5fb8', var=0.08, seed=3, grid=6, grid_rgb='#9fb4d8')
    tex[64:, :64] = c.swatch(64, '#eeeeea', var=0.04, seed=4)
    tex[64:, 64:] = c.swatch(64, '#9a9ca0', var=0.06, seed=5)
    fxt = np.zeros((256, 256, 4))
    fxt[:, :128] = c.strip_rgba(128, 256, '#ffffff', '#8fd8ff', core=0.07, halo=0.26, a_core=0.95, a_halo=0.35, fade=0.16)
    fxt[:128, 128:] = c.radial_rgba(128, '#4f86e0', '#1d3f9a', a_max=0.30, power=1.5)
    parts = [nifkit.Part('sats', sats, NAME + '.dds', emissive=(0.12, 0.12, 0.12)),
             nifkit.Part('arc', fx, NAME + '_fx.dds', **c.GLOW)]
    return c.finish(KEY, parts, {NAME + '.dds': (tex, 'dxt1'), NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('the satellites (18 units: a real one is some 50 m in a 265,000 km ring) and the brightness of the arc line; the slight upward bow so the arc reads as an arc from the game camera',
                     'four satellites on 150 units of ring; the arc ribbon always faces the game camera (pitch 50), so from a lower camera it thins',
                     'whether the thin self-lit arc reads over the starfield at the default zoom without looking like a wire, and how it sits with the Starbase (fScale 0.3) of the Geostationary Platform'))


def c5atlas(m, rect):
    return c.c5.atlas(m, *rect)


if __name__ == '__main__':
    build()
