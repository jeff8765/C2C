# -*- coding: utf-8 -*-
"""Richat Structure, the Eye of the Sahara: concentric, slightly oval rings of low dark cuestas and pale sand
bands, a rough lighter centre with dark knobs, a tongue of orange dunes spilling over from the north-east
(brief: staging/AN/art_AN.tsv).

One heightfield (48 x 48, skirted). Each ring is a cuesta: a steep face looking inward to the centre and a long
gentle back slope outward; between the rings the sand bands lie flat about one unit above the ground; outside the
outermost ring everything sinks below the ground. Relief is low (the highest ridge 9 units, a hill is about 30):
the bull's-eye reads by colour contrast, which is exaggerated - nearly black rock rings against cream and orange sand.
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
import _m1_common as cm  # noqa: E402

NAME = 'hz_nw_richat'
TERRAINS = ['desert', 'dunes']
SIZE = 178.0
# rings: (radius of the steep inner face, height, width of the back slope)
RINGS = [(70.0, 7.0, 8.0), (50.0, 9.0, 9.0), (32.0, 7.5, 8.0)]
DUNE_DIR = np.radians(45.0)        # the dunes come in from the north-east
BASE = 3.0                         # height of the sand bands between the rings


def radius(X, Y):
    """Oval, slightly irregular radius (the structure is about 10 % longer north-south)."""
    a = np.arctan2(Y, X)
    w = tk.fbm(np.stack([np.cos(np.ravel(a)) * 2, np.sin(np.ravel(a)) * 2, np.zeros(np.size(a))], 1), 1.0, 2, 3).reshape(np.shape(X))
    return np.hypot(X, Y / 1.1) * (1 + 0.05 * (w - 0.5))


def dunes(X, Y):
    """Height of the dune tongue (0 outside it) and its mask."""
    u = X * np.cos(DUNE_DIR) + Y * np.sin(DUNE_DIR)                   # towards the north-east
    v = -X * np.sin(DUNE_DIR) + Y * np.cos(DUNE_DIR)
    tongue = tk.smoothstep(18, 60, u) * tk.smoothstep(34, 14, np.abs(v - 0.15 * u))
    rip = 0.5 + 0.5 * np.sin(u / 4.2 + 1.5 * np.sin(v / 9.0))
    return tongue * (1.5 + 3.5 * rip ** 2), tongue


def heights(X, Y):
    r = radius(X, Y)
    p = tk.p3(X, Y)
    out = r + (tk.fbm(p, 1 / 9.0, 2, 13).reshape(X.shape) - 0.5) * 6     # ragged outer edge
    R0 = RINGS[0][0]
    # BASE: the sand bands lie 3 units up (r6-3d, 2026-11-13: flat tiles rise up to +2 at the plot edges and
    # would swallow anything lower; every visible surface but the outer ring's dive is at z >= 2.7)
    h = np.where(out < R0, BASE, -34.0)
    for k, (R, H, W) in enumerate(RINGS):
        rr = out if k == 0 else r
        face = tk.smoothstep(R - 2.5, R, rr)                          # steep inner face
        back = np.clip(1 - (rr - R) / W, 0, 1) ** 1.3                 # gentle outward dip slope
        base = 0.0 if k == 0 else BASE                                # the outermost ring's back slope ends at 0 ...
        ring = np.where(rr >= R, base + (BASE + H - base) * back, BASE + H * face)
        if k > 0:
            ring = np.where(rr < R + W, ring, -4.0)                   # inner rings: nothing beyond their back slope
        h = np.maximum(h, ring)
    # the rough centre: a low dome with dark knobs
    knobs = tk.ridged(p, 1 / 7.0, 2, 5).reshape(X.shape)
    h = np.maximum(h, (BASE + 0.5 + 3.0 * knobs ** 3) * tk.smoothstep(22, 8, r))
    h = h + 0.6 * (tk.fbm(p, 1 / 6.0, 2, 9).reshape(X.shape) - 0.5)
    dh, _ = dunes(X, Y)
    h = h + dh * tk.smoothstep(R0 + 6, R0 - 6, out)
    # rim fix 2026-11-13 (M3, after in-game pictures showed a vertical disc wall): ... and then dives on a slope to
    # -34 beyond the ragged outline (rough / dropped ground must never see a wall)
    R0W = R0 + RINGS[0][2]
    h = np.where(out > R0W, -34.0 * np.clip((out - R0W) / 9.0, 0, 1) ** 1.7, h)
    return np.maximum(h, -34.0)


def shader(S):
    P, N = S['P'], S['N']
    X, Y, z = P[:, 0], P[:, 1], P[:, 2]
    r = radius(X, Y)
    n = tk.fbm(P, 1 / 5.0, 3, 21)
    # sand bands between the rings, from outside in: cream-yellow, orange, the rough lighter centre
    sand = tk.ramp(r + 3 * (n - 0.5), [(0, '#a68a6c'), (27, '#b0906e'), (33, '#d8975a'), (49, '#d8975a'),
                                        (52, '#ead39c'), (69, '#ead39c'), (73, '#c79858')])
    # rock: the cuesta ridges, nearly black, purple-brown on the middle ring
    rock = tk.ramp(r, [(0, '#3a302c'), (42, '#3a302c'), (48, '#4c2c32'), (61, '#4c2c32'), (67, '#3e342c'), (95, '#3e342c')])
    rock = rock * (0.85 + 0.3 * n)[:, None]
    ridge = tk.smoothstep(BASE + 0.8, BASE + 2.2, z) * (r > 22)
    ridge = np.maximum(ridge, tk.smoothstep(BASE - 0.5, BASE - 1.5, z) * (r > 66))       # the outer ring's dive
    centre_knob = tk.smoothstep(BASE + 1.2, BASE + 2.5, z) * (r < 22)
    col = tk.mix(sand, rock, np.maximum(ridge, centre_knob * 0.9))
    # the dune tongue: orange, crests lighter, lee sides darker
    _, tongue = dunes(X, Y)
    dune = tk.mix(np.tile(tk.C('#d9883e'), (len(P), 1)), tk.C('#e8a456'), tk.smoothstep(0.0, 0.6, N[:, 0] + N[:, 1]))
    col = tk.mix(col, dune, tk.smoothstep(0.15, 0.5, tongue))
    # rim fix (M3): the dive below the ground takes a neutral desert-sand colour, so on dropped ground it reads as
    # a sandy slope, not a dark plinth
    col = tk.mix(col, tk.mix(np.tile(tk.C('#b08448'), (len(P), 1)), tk.C('#9a7040'), n), tk.smoothstep(0.5, -3.0, z) * (r > 70))
    ao = PROBE.ao(P, N, radius=14, dirs=8, steps=6, strength=0.8)
    return np.clip(col * (0.65 + 0.35 * ao)[:, None], 0, 1)


def build():
    global PROBE
    # a polar grid (72 spokes) keeps the rings round; radii packed at each ring's steep inner face
    radii = list(np.arange(3.0, 79.0, 3.4))
    for R, H, W in RINGS:
        radii += [R - 3.0, R - 1.8, R - 0.8, R + 0.3, R + 1.8, R + W * 0.5]
    # rim fix (M3): three extra rings carry the sloped dive to -34; 6,264 triangles, 4 percent over the 6,000 aim -
    # accepted, a slope needs the rings and the polar grid cannot thin them per sector
    radii = np.unique(np.round(np.r_[radii, 79.0, 81.5, 84.0, 87.0], 1))
    m = cm.polar_mesh(radii, 72, heights, 1.0, 1.1)
    m.v[:, :2] = np.clip(m.v[:, :2], -88, 88)                         # rim fix (M3): only deep vertices are clipped
    m.crease_normals(60.0)
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, shader, ss=2)
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    part = nifkit.Part('rings', m, NAME + '.dds', kind='opaque')
    return landmark.finish(NAME, [part], {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAINS, refs=['barringer', 'uluru'])


if __name__ == '__main__':
    build()
