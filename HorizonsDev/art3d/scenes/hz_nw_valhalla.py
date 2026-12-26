# -*- coding: utf-8 -*-
"""Valhalla: the great multi-ring impact basin of Callisto, a bright bullseye 3,800 km across.

Brief (staging/AS/art_AS.tsv): VERY LOW RELIEF, mostly a pattern; a bright, smooth round centre about a third of the
plot wide; six to eight concentric rings out to the plot's edges, NOT perfect circles - broken, wavy, partly missing,
low ridges and narrow troughs (3-6 percent of the game mountain, enough for thin shadows); centre pale grey-white
fading outwards, dark brownish grey ground between the rings, everything peppered with small bright crater dots
(Callisto's signature); exaggerate the bright-centre / dark-ring contrast.

One opaque part (512 DXT1, planar uvs): a polar heightfield of 72 segments x 34 rings. Ground at +1, the centre a
smooth patch, seven rings at r = 33-75 as inward-facing scarps (steep inner face, gentle outer back slope, up to 4.5
units) with a narrow trough at the foot of each, every ring wandering in radius and broken by gaps from angular
noise; the edge sinks to -4 at r = 89. Thin shadows of the scarps are baked from the game's sun. The dark ring zone
fades into the light icy Callisto terrain over the last 20 units.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402
import _m4_common as cm  # noqa: E402

NAME = 'hz_nw_valhalla'
TERRAIN = 'callisto'
SIZE = 178.0
RC = 28.0                                          # bright centre radius
RINGS = [33.0, 40.0, 47.0, 54.0, 61.0, 68.0, 75.0]
BASE = 3.7                       # review 2026-11-13 (r6-3d): lowest visible surface (base - 0.2 noise - 1.0 trough) >= 2.5; flat tiles rise up to 2 at the plot edge


def ring_field(X, Y):
    """Height of the ring scarps (0..4.5) and a trough term, from the rings' wandering radii and gaps."""
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    h = np.zeros(np.shape(X))
    tr = np.zeros(np.shape(X))
    for k, R in enumerate(RINGS):
        wob = 1.3 * np.sin(3 * a + k * 1.7) + 0.8 * np.sin(5 * a + k * 0.9) \
            + 1.6 * (cm.fbm2(np.cos(a) * 3, np.sin(a) * 3 + k * 7, 1.0, 2, 30 + k) - 0.5)
        d = r - (R + wob)                                     # > 0 outside the ring line
        # present along about 70 percent of the circle, with gaps
        gap = tk.smoothstep(0.45, 0.56, cm.fbm2(np.cos(a) * 3.2 + k * 3.1, np.sin(a) * 3.2, 1.0, 2, 50 + k))
        amp = (4.5 - 0.25 * k) * gap
        # scarp facing inwards: steep rise at d = 0, gentle back slope over 6 units
        prof = np.where(d < 0, np.exp(-(d / 0.9) ** 2), np.exp(-(d / 5.0) ** 1.3))
        h = np.maximum(h, amp * prof)
        tr = np.maximum(tr, gap * np.exp(-((d + 2.2) / 1.1) ** 2))      # narrow trough at the foot
    return h, tr


def heights(X, Y):
    r = np.hypot(X, Y)
    h, tr = ring_field(X, Y)
    z = BASE + 0.4 * (cm.fbm2(X, Y, 1 / 9.0, 2, 3) - 0.5) + h * tk.smoothstep(RC - 2, RC + 4, r) - 1.0 * tr
    return z - (z + 4.0) * tk.smoothstep(83.0, 89.5, r)


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, y)
    n1 = tk.fbm(P, 1 / 4.0, 3, 11)
    n2 = tk.fbm(P, 1 / 16.0, 3, 12)
    h, tr = ring_field(x, y)
    # dark brownish-grey cratered ground, the bright centre fading outward (with a soft, irregular edge)
    ground = tk.mix(np.tile(tk.C('#4e4944'), (len(P), 1)), tk.C('#625c55'), n2) * (0.9 + 0.18 * n1)[:, None]
    cen = tk.smoothstep(RC + 8.0, RC - 6.0, r + 8.0 * (n2 - 0.5))
    halo = tk.smoothstep(RC + 30.0, RC, r) * 0.35                     # the bright material thins outwards
    centre = tk.mix(np.tile(tk.C('#c8c3b8'), (len(P), 1)), tk.C('#d8d4ca'), n1)
    col = tk.mix(ground, centre, np.clip(cen + halo, 0, 1))
    # ring crests catch frost: lighter; troughs darker
    col = tk.mix(col, tk.C('#a8a298'), np.clip(h / 4.5, 0, 1) * 0.55)
    col = col * (1 - 0.35 * tr)[:, None]
    # bright crater dots everywhere (Callisto's signature), denser out in the dark zone
    sh, rim = cm.craterlets(P, n=420, rmin=0.7, rmax=3.2, extent=88, seed=21)
    dots = np.clip(-sh * 1.6, 0, 1)
    col = tk.mix(col, tk.C('#ecebe6'), dots * tk.smoothstep(RC - 8, RC + 8, r))
    # the edge: into the light icy Callisto terrain
    patch = tk.fbm(P, 1 / 11.0, 3, 77)
    col = tk.mix(col, cm.terrain_rgb(TERRAIN) * 0.97, np.clip(tk.smoothstep(52.0, 86.0, r + 22 * (patch - 0.5)), 0, 1))
    # light: ambient occlusion and the scarps' thin shadows from the game's sun
    ao = PROBE.ao(P, N, radius=10, dirs=10, steps=6, strength=0.8)
    shd = PROBE.shadow(P, N, soft=1.0)
    fadeout = np.clip(tk.smoothstep(52.0, 86.0, r + 22 * (patch - 0.5)), 0, 1)
    shade = 1 - (1 - (0.7 + 0.3 * ao) * (0.6 + 0.4 * shd)) * (1 - fadeout)
    # the edge slope dives under the terrain; where it faces away from the sun it would draw a dark outline
    L = np.array([0.567, -0.434, 0.700]) / np.linalg.norm([0.567, -0.434, 0.700])
    lam = np.clip(N @ L, 0, 1)
    edge = tk.smoothstep(82.0, 86.0, r)
    shade = shade * (1 + edge * np.clip(0.68 / np.maximum(0.3 + 0.95 * lam, 0.3) - 1, 0, 1.2))
    return np.clip(col * shade[:, None], 0, 1)


def build():
    global PROBE
    radii = cm.graded_radii([(0, RC - 6, 5), (RC - 6, 84, 27), (84, 89, 2)])
    m = cm.polar_mesh(radii, 72, heights, skirt=2.0)
    m.crease_normals(60.0)
    cm.planar(m, SIZE)
    PROBE = tk.HeightProbe(m, res=384)
    img = tk.bake(m, 512, shader, ss=2)
    print(mk.budget(m))
    # rough-ground rule 2026-11-13: the basin's edge slopes outward and down to -34 (was a drop to -6 at r 86-89)
    m = cm.slope_rim_ragged(m, 70.0, amp=5.0)
    parts = [nifkit.Part('basin', m, NAME + '.dds', kind='opaque')]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAIN, refs=['everest', 'uluru'])
    cm.button(NAME, TERRAIN, pitch=70, frame=0.85, target_z=1.0, contrast=1.3)
    cm.notes(NAME,
             'the ring scarps (up to 4.5 units; the real ones are a few hundred metres on a basin 3,800 km wide), the contrast between the bright centre and the dark ring zone, and the size of the bright crater dots',
             'seven rings where the real basin has dozens of arcs; the dark Callisto of the brief meets a light icy Callisto terrain in the game, so the ring zone has to fade to light at the edge',
             'whether 1-4 unit scarps are visible at all at the real zoom (their baked shadows carry most of the pattern), and how the dark disc sits on the bright Callisto terrain')


if __name__ == '__main__':
    build()
