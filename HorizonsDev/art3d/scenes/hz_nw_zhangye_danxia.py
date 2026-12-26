# -*- coding: utf-8 -*-
"""Zhangye Danxia: four parallel, sharp-crested, rain-furrowed ridges painted with tilted rainbow strata
(brief: staging/AN/art_AN.tsv).

One heightfield (50 x 50; triangles wholly under the ground removed, no skirt) + a soft clay-wash decal. The ridges run west-north-west to east-south-east, lowest in front, highest at the
back, so the camera (looking north) sees each one's sunlit south flank; rills cut every flank; the gullies between
them are narrow. The strata are a tilted plane (24 degrees) cut by the surface, so the stripes curve over the ridges
exactly as on the real hills. Exaggerated: stripe width (about 12 bands per ridge instead of 20+) and saturation.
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

NAME = 'hz_nw_zhangye_danxia'
TERRAINS = ['rocky', 'badland', 'barren']
SIZE = 176.0
ANG = np.radians(-18.0)            # ridge direction: x axis turned 18 degrees clockwise (WNW - ESE)
# (across, height, half-width, along from, along to): the ridges overlap but do not all run the full width
RIDGES = [(-52.0, 24.0, 20.0, -95.0, 45.0), (-16.0, 32.0, 21.0, -60.0, 95.0), (20.0, 40.0, 22.0, -95.0, 70.0),
          (54.0, 46.0, 20.0, -50.0, 95.0)]


def frame(X, Y):
    a = X * np.cos(ANG) + Y * np.sin(ANG)                # along the ridges
    s = -X * np.sin(ANG) + Y * np.cos(ANG)               # across (north-ish)
    return a, s


def noise(X, Y, scale, seed, octaves=3):
    return tk.fbm(tk.p3(X, Y), scale, octaves, seed).reshape(np.shape(X))


def heights(X, Y):
    a, s = frame(X, Y)
    s = s + 7 * np.sin(a / 23.0) + (noise(X, Y, 1 / 20.0, 3) - 0.5) * 8      # ridges meander
    h = np.full(X.shape, -4.0)
    for k, (s0, H, w, a0, a1) in enumerate(RIDGES):
        crest = H * (0.5 + 0.7 * noise(X, Y, 1 / 30.0, 10 + k))               # knobs and saddles along the crest
        crest = crest * tk.smoothstep(a0, a0 + 30, a) * tk.smoothstep(a1, a1 - 30, a)
        t = 1 - np.sqrt((s - s0) ** 2 + 2.5 ** 2) / w + 2.5 / w                  # a slightly rounded crest line
        tc = np.clip(t, 0, 1)
        prof = np.where(t > 0, crest * tc ** 1.25 * (1.35 - 0.35 * tc), 8 * t)  # rounded flanks, sharp crest
        h = np.maximum(h, prof)                                                  # flanks run on below the ground
    # rain rills: grooves running straight down the flanks (stretched across the ridge direction)
    rill = tk.ridged(np.stack([a.ravel() * 1.0, s.ravel() * 0.18, np.zeros(a.size)], 1), 1 / 5.5, 2, 7).reshape(X.shape)
    h = h - 1.8 * rill * tk.smoothstep(4, 14, h) * tk.smoothstep(0.97, 0.8, np.clip(h / 46.0, 0, 1) + 0.0)
    # the whole range dies out into the ground along a rounded, ragged outline well inside the plot (in-game
    # pictures 2026-11-13: the square-edged version with its -4 floor showed as a striped slab in a square)
    e = 82 - (0.3 * np.maximum(np.abs(X), np.abs(Y)) + 0.7 * np.hypot(X, Y) * 0.86)
    e = e + (noise(X, Y, 1 / 15.0, 31) - 0.5) * 24
    f = tk.smoothstep(2, 32, e) * tk.smoothstep(86, 70, np.maximum(np.abs(X), np.abs(Y)))   # never cut by the grid edge
    h = h * f - 4.0 * (1 - f)
    return np.maximum(h, -4.0)


STRATA = ['#b8402a', '#d9823a', '#e2b24e', '#c0462e', '#efe0bd', '#8e9a74', '#d27848', '#9a6a8e',
          '#e8a08a', '#c85834', '#e6c46a', '#a7b08a', '#b4483a', '#f0d6a8', '#9e7090', '#d98c44']


def shader(S):
    P, N = S['P'], S['N']
    a, s = frame(P[:, 0], P[:, 1])
    # strata dipping about 28 degrees towards the west-north-west (and a little to the south): on every flank the
    # stripes run as parallel diagonals instead of contour rings
    t = P[:, 2] + np.tan(np.radians(28)) * a + 0.22 * s + 2.0 * (tk.fbm(P, 1 / 26.0, 2, 3) - 0.5)
    width = 2.9 + 1.3 * tk.fbm(np.stack([t, np.zeros_like(t), np.zeros_like(t)], 1), 1 / 9.0, 2, 4)
    idx = np.floor(t / width + 100).astype(int)
    cols = np.array([tk.C(c) for c in STRATA])
    col = cols[idx % len(STRATA)]
    # soft contacts between bands
    frac = (t / width) % 1.0
    col = col * (0.9 + 0.1 * np.sin(np.pi * frac))[:, None]
    # rills darken a little; crests weather paler
    col = col * (0.88 + 0.2 * tk.fbm(P, 1 / 3.0, 2, 9))[:, None]
    # gullies and the foot: reddish clay wash with a few green tufts; near the ground a neutral brown-grey
    low = tk.smoothstep(3.5, 0.5, P[:, 2])
    clay = tk.mix(np.tile(tk.C('#8a5a40'), (len(P), 1)), tk.C('#6e5a48'), tk.smoothstep(0.4, 0.7, tk.fbm(P, 1 / 10.0, 2, 5)))
    tufts = tk.smoothstep(0.62, 0.7, tk.fbm(P, 1 / 1.8, 2, 11))
    clay = tk.mix(clay, tk.C('#4f5a34'), tufts * 0.8)
    col = tk.mix(col, clay, low * 0.85)
    ao = PROBE.ao(P, N, radius=20, dirs=10, steps=8, strength=0.9)
    shade = 0.6 + 0.4 * ao
    shade = shade + (1 - shade) * tk.smoothstep(6, 1, P[:, 2]) * 0.6
    return np.clip(col * shade[:, None], 0, 1)


def build():
    global PROBE
    X, Y = mk.field(50, 50, SIZE)
    H = heights(X, Y)
    H = cm.toe(X, Y, H)                                      # slopes run on down to -34 below the outline
    m = mk.heightfield(H, SIZE, skirt=0, uv=False)
    m = cm.drop_underground(m, -30.0).smooth_normals()      # no floor, no skirt (they showed in the game)
    m.crease_normals(60.0)
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, shader, ss=2)
    deck = cm.ground_decal(176.0, n=12, z=2.0)
    print(mk.budget([m, deck]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('ridges', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('wash', deck, NAME + '_wash.dds', kind='blend')]
    tex = {NAME + '.dds': (img, 'dxt1'), NAME + '_wash.dds': (wash_texture(), 'dxt5')}
    return landmark.finish(NAME, parts, tex, terrain=TERRAINS, refs=['everest', 'uluru'])


def wash_texture(res=256, size=176.0):
    """Soft blended ground around the ridges' feet: reddish clay wash fading 15-20 units out, so the ridges die
    into the terrain without a contact line (like Monument Valley's sand)."""
    P = cm.decal_points(res, size)
    H = heights(P[:, 0], P[:, 1]).reshape(res, res)
    a = (H > -1.0).astype(float)
    for _ in range(14):                                        # soft spread outward (about 14 texels = 10 units)
        a = np.maximum(a, 0.82 * (np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 4)
    a = a.ravel()
    n = tk.fbm(P, 1 / 10.0, 3, 61)
    a = np.clip(a * (0.8 + 0.4 * n) - 0.1, 0, 1) * 0.6
    a = a * tk.smoothstep(96, 72, np.hypot(P[:, 0], P[:, 1]))
    col = tk.mix(np.tile(tk.C('#8a5a40'), (len(P), 1)), tk.C('#9c6c4c'), n)
    return np.concatenate([col, a[:, None]], 1).reshape(res, res, 4)


if __name__ == '__main__':
    build()
