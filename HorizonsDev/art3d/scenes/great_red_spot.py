# -*- coding: utf-8 -*-
"""Great Red Spot: Jupiter's giant anticyclone as a flat, alpha-blended decal on a gas-giant plot.

One part, kind 'blend' (NiAlphaProperty 0x12ED threshold 0 + NiZBufferProperty 0xD: blended, sorted, no depth
write): an elliptical sheet 168 x 104 units (wider east-west, as the storm is), floating 2.5 units above the ground at
its rim and 4 at its centre so that the terrain's small bumps do not cut through it. The 512 x 512 DXT5 texture:
brick-red core, spiral streaks turning anticlockwise (an anticyclone in the southern hemisphere turns
anticlockwise seen from above), the pale collar ("Red Spot Hollow") around it, a turbulent tan wake, and alpha
fading to nothing at the rim so it melts into the cloud bands of the terrain.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_great_red_spot'
RX, RY = 84.0, 52.0


def sheet(seg=64, rings=10):
    v, f = [np.array([0.0, 0.0, 4.0])], []
    for k in range(1, rings + 1):
        t = k / rings
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        z = 2.5 + 1.5 * (1 - t * t)
        v.append(np.stack([RX * t * np.cos(a), RY * t * np.sin(a), np.full(seg, z)], 1))
    v = np.vstack(v)
    for j in range(seg):
        f.append((0, 1 + j, 1 + (j + 1) % seg))
    for k in range(1, rings):
        b0, b1 = 1 + (k - 1) * seg, 1 + k * seg
        for j in range(seg):
            jn = (j + 1) % seg
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    m = mk.Mesh(v, f)
    mk.planar_uv(m, extent=(-RX, RX, -RY, RY))
    return m.smooth_normals()


def texture(size=512):
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    qx, qy = (xx - 0.5) * 2, -(yy - 0.5) * 2          # v runs south: flip so qy is north
    r = np.hypot(qx, qy)
    th = np.arctan2(qy, qx)
    # anticlockwise spiral: inner parts lead
    tw = th - 2.6 * (1 - np.clip(r, 0, 1)) ** 1.4
    P = tk.p3(r * 6.0, np.cos(tw) * 2.2, np.sin(tw) * 2.2)
    streak = tk.fbm(P, 1.0, 5, 3).reshape(r.shape)
    fine = tk.fbm(tk.p3(r * 18.0, np.cos(tw) * 7, np.sin(tw) * 7), 1.0, 3, 8).reshape(r.shape)
    s = np.clip(streak * 0.75 + fine * 0.35, 0, 1)
    core = tk.ramp(s.ravel(), [(0.0, '#6e2418'), (0.45, '#a63d26'), (0.7, '#c45a3a'), (1.0, '#dd8a62')]).reshape(r.shape + (3,))
    mid = tk.ramp(s.ravel(), [(0.0, '#b14a2e'), (0.5, '#d27a55'), (0.75, '#e6b08a'), (1.0, '#f0d6b6')]).reshape(r.shape + (3,))
    collar = tk.ramp(s.ravel(), [(0.0, '#e7cfae'), (1.0, '#fbf1df')]).reshape(r.shape + (3,))
    wake = tk.ramp(s.ravel(), [(0.0, '#9c6a48'), (0.6, '#c99f78'), (1.0, '#e4caa6')]).reshape(r.shape + (3,))
    col = core
    col = tk.mix(col.reshape(-1, 3), mid.reshape(-1, 3), tk.smoothstep(0.32, 0.55, r).ravel()).reshape(r.shape + (3,))
    col = tk.mix(col.reshape(-1, 3), collar.reshape(-1, 3), tk.smoothstep(0.68, 0.8, r).ravel()).reshape(r.shape + (3,))
    col = tk.mix(col.reshape(-1, 3), wake.reshape(-1, 3), tk.smoothstep(0.86, 0.94, r).ravel()).reshape(r.shape + (3,))
    # a darker eye-wall ring where the red meets the collar
    ring = np.exp(-((r - 0.66) / 0.035) ** 2) * (0.5 + 0.5 * s)
    col = col * (1 - 0.25 * ring)[..., None]
    a = tk.smoothstep(1.0, 0.86, r + (fine - 0.5) * 0.12)
    a = np.clip(a * (0.96 + 0.04 * s), 0, 1)
    return np.concatenate([np.clip(col, 0, 1), a[..., None]], -1)


def build():
    m = sheet()
    part = nifkit.Part('red_spot', m, NAME + '.dds', kind='blend', emissive=(0.05, 0.05, 0.05))
    print(mk.budget(m))
    return landmark.finish(NAME, [part], {NAME + '.dds': (texture(), 'dxt5')}, terrain='jupiter', refs=['uluru'])


if __name__ == '__main__':
    build()
