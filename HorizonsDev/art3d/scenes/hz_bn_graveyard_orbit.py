# -*- coding: utf-8 -*-
"""Graveyard Orbit (round 9, batch BR; map resource on CISLUNAR plots) - the disposal orbit of dead satellites.

Parts:
* 'derelicts' (opaque): five dead craft tumbling at different tilts over about 120 units, z 30-62: a drum
  satellite with one solar wing snapped and bent, a box bus with one faded wing, a spent upper stage (a long
  cylinder with a nozzle), a small sphere with four long whip antennas (after Vanguard 1, the oldest object still
  in orbit) and a box with a dish. Dull grey, faded gold foil, dark faded panels: a 128 swatch atlas, DXT1.
No line, no glow: the Geostationary Arc is the bright, ordered one; this is the dark, disordered one.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402

KEY = 'graveyard_orbit'
NAME = 'hz_bn_' + KEY
GOLD, PANEL, GREY, DARK = (0.02, 0.48, 0.02, 0.48), (0.52, 0.98, 0.02, 0.48), (0.02, 0.48, 0.52, 0.98), (0.52, 0.98, 0.52, 0.98)


def piece(m, rect, axis='z'):
    return c.uv_into(m, rect, axis)


def drum():
    body = piece(mk.cylinder(6.0, 11.0, seg=12, z0=-5.5), GOLD, 'y')
    w1 = piece(mk.box(11.0, 5.0, 0.5, z0=-0.25), PANEL)
    w1.translate(6.0 + 5.5, 0, 2.0)
    w2 = piece(mk.box(5.0, 5.0, 0.5, z0=-0.25), PANEL)          # the snapped wing, bent down
    c.transform(w2, c.R(0, 40, 0), (-6.0 - 2.4, 0, 0.5))
    return mk.merge([body, w1, w2])


def bus():
    b = piece(mk.box(9.0, 7.0, 7.0, z0=-3.5), GREY, 'y')
    w = piece(mk.box(12.0, 5.5, 0.5, z0=-0.25), PANEL)
    w.translate(4.5 + 6.5, 0, 0)
    return mk.merge([b, w])


def stage():
    t = piece(mk.cylinder(3.6, 18.0, seg=10, z0=-9.0), GREY, 'y')
    n = piece(mk.cylinder(1.8, 3.5, seg=8, r_top=3.0, z0=-12.5), DARK, 'y')
    return mk.merge([t, n])


def vanguard():
    s = piece(mk.sphere(4.0, seg=10, rings=6), GREY, 'y')
    ants = []
    for k in range(4):
        a = piece(mk.cylinder(0.35, 14.0, seg=4, caps=False), GREY, 'y')
        c.transform(a, c.R(0, 60, 90 * k + 45))
        ants.append(a)
    return mk.merge([s] + ants)


def dish_box():
    b = piece(mk.box(7.0, 7.0, 6.0, z0=-3.0), GOLD, 'y')
    d = mk.cone(5.0, 2.5, seg=10, z0=0.0)
    d.v[:, 2] *= -1
    d.f = d.f[:, ::-1].copy()
    d.smooth_normals()
    d.translate(0, 0, -3.0)
    piece(d, GREY)
    return mk.merge([b, d])


def build():
    specs = [(drum(), (-38.0, 14.0, 52.0), (25, 70, 10)),
             (bus(), (30.0, 30.0, 58.0), (-30, 15, 130)),
             (stage(), (40.0, -22.0, 38.0), (70, 10, -35)),
             (vanguard(), (-8.0, -30.0, 33.0), (20, 30, 10)),
             (dish_box(), (2.0, 8.0, 46.0), (140, -25, 60))]
    ms = []
    for m, t, r in specs:
        m.v *= 1.45                                                # review 1: 10-unit craft were ~10 px at game zoom
        c.transform(m, c.R(*r), (t[0] * 1.15, t[1] * 1.15, t[2]))
        ms.append(m)
    m = mk.merge(ms)
    tex = np.zeros((128, 128, 4))
    tex[:64, :64] = c.swatch(64, '#a88a50', var=0.3, seed=2, scale=0.35)          # faded, crinkled gold foil
    tex[:64, 64:] = c.swatch(64, '#3a4458', var=0.15, seed=3, grid=5, grid_rgb='#6a7486')
    tex[64:, :64] = c.swatch(64, '#a0a09a', var=0.12, seed=4, scale=0.3)
    tex[64:, 64:] = c.swatch(64, '#4c4a48', var=0.1, seed=5)
    parts = [nifkit.Part('derelicts', m, NAME + '.dds', emissive=(0.12, 0.12, 0.12))]
    return c.finish(KEY, parts, {NAME + '.dds': (tex, 'dxt1')},
                    ('five derelicts 14-30 units each, packed into one plot (the real graveyard belt is a thin ring some 300 km above the geostationary arc)',
                     'simple boxes and cylinders; the whip antennas are thin and may break up at game zoom',
                     'whether the dull craft read on black at the default zoom (they are deliberately not self-lit), and how they sit round the small Starbase (fScale 0.15) of the Salvage Tender'))


if __name__ == '__main__':
    build()
