# -*- coding: utf-8 -*-
"""Heliopause (round 9, batch BR; map resource on TRANSNEPTUNIAN_SPACE plots) - the boundary where the solar wind
meets the interstellar medium (Voyager 1 crossed it in 2012, Voyager 2 in 2018).

Parts:
* 'sheet' (blend, self-lit): a large translucent curved sheet, 160 units wide and 64 high, standing across the plot
  (z 12-78), bowed and leaning back towards the north so the game camera sees its face; pale blue at the left,
  violet at the right, alpha at most 0.28 inside, fading to 0 at the bottom and both sides, with a soft brighter
  edge along the top (the boundary itself).
* 'probe' (opaque): a tiny probe (dish, bus, one long boom) crossing the boundary, 14 units, after the icon.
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

KEY = 'heliopause'
NAME = 'hz_bn_' + KEY
NX, NZ = 17, 6
W, Hh, Z0 = 160.0, 64.0, 12.0
LEAN = 28.0


def sheet_point(u, h):
    """u -1..1 across, h 0..1 up."""
    x = u * W / 2
    y = 18.0 - 30.0 * u ** 2 + h * Hh * np.sin(np.radians(LEAN))
    z = Z0 + h * Hh * np.cos(np.radians(LEAN))
    return np.array([x, y, z])


def build():
    us = np.linspace(-1, 1, NX)
    hs = np.linspace(0, 1, NZ)
    v = np.array([sheet_point(u, h) for h in hs for u in us])
    uv = np.array([[(u + 1) / 2, 1 - h] for h in hs for u in us])
    f = []
    for j in range(NZ - 1):
        for i in range(NX - 1):
            a = j * NX + i
            f += [(a, a + 1, a + NX + 1), (a, a + NX + 1, a + NX)]
    sh = mk.Mesh(v, np.array(f), uv=uv)
    sh.n = np.tile(c.VIEW, (len(v), 1))
    if (sh.face_normals() @ c.VIEW).mean() < 0:
        sh.f = sh.f[:, ::-1].copy()
    # texture: u across = columns, v (0 = top) = rows
    S = 256
    yy, xx = (np.mgrid[0:S, 0:S] + 0.5) / S
    hgt = 1 - yy
    across = tk.smoothstep(0.0, 0.18, xx) * tk.smoothstep(1.0, 0.82, xx)
    body = 0.22 * tk.smoothstep(0.0, 0.7, hgt) * (0.8 + 0.4 * c.c5.fbm2(xx * 5, yy * 3, 1.0, 3, 7))
    edge = 0.75 * np.exp(-((hgt - 0.93) / 0.05) ** 2) * (0.85 + 0.3 * c.c5.fbm2(xx * 8, yy, 1.0, 2, 9))
    a = np.clip((body + edge) * across, 0, 1)
    side = c.c5.mix2(np.broadcast_to(tk.C('#6fb4ff'), (S, S, 3)), np.broadcast_to(tk.C('#b07cff'), (S, S, 3)), np.clip(xx * 1.2 - 0.1, 0, 1))
    col = c.c5.mix2(side, np.broadcast_to(tk.C('#eef4ff'), (S, S, 3)), np.clip(edge / 0.75, 0, 1) * 0.8)
    fxt = c.c5.rgba(col, a)
    # probe: bus + dish + boom, near the top edge, right of centre
    bus = c.uv_into(mk.box(4.0, 4.0, 3.0, z0=-1.5), (0.05, 0.45, 0.05, 0.95))
    dish = mk.cone(5.0, 2.2, seg=10, z0=1.5)
    c.uv_into(dish, (0.55, 0.95, 0.05, 0.95))
    boom = c.uv_into(mk.cylinder(0.45, 13.0, seg=4, caps=False), (0.05, 0.45, 0.05, 0.95), 'y')
    c.transform(boom, c.R(0, 90, 0), (0, 0, 0))
    probe = mk.merge([bus, dish, boom])
    top = sheet_point(0.32, 0.93)
    c.transform(probe, c.R(-55.0, 0, 25.0), top + np.array([0, -2.0, 0]))
    tex = np.zeros((32, 32, 4))
    tex[:, :16] = c.swatch(32, '#c8a86a', var=0.1)[:, :16]
    tex[:, 16:] = c.swatch(32, '#f0f0ec', var=0.03)[:, 16:]
    parts = [nifkit.Part('probe', probe, NAME + '.dds', emissive=(0.25, 0.25, 0.25)),
             nifkit.Part('sheet', sh, NAME + '_fx.dds', **c.GLOW)]
    return c.finish(KEY, parts, {NAME + '.dds': (tex, 'dxt1'), NAME + '_fx.dds': (fxt, 'dxt5')},
                    ('the boundary is invisible in reality (a change in particle counts and magnetic field): drawn as a glowing sheet, blue to violet, after the icon; the probe stands for Voyager',
                     'a single-sided-looking sheet drawn double-sided; on neighbouring Heliopause plots the sheets line up into a curtain',
                     'whether the sheet hides units / the lighthouse (fScale 0.8) of the Heliopause Station or looks like a grey veil; whether the curved top edge reads as a boundary at the default zoom'))


if __name__ == '__main__':
    build()
