# -*- coding: utf-8 -*-
"""Twelve Apostles: tall golden limestone sea stacks standing alone in the surf on a pale shallow shelf.

Water plot (COAST, bCoastalOnly - land lies on SOME side, the model cannot know which): so there is no mainland
wall. The stacks are the whole subject; nothing touches the plot edge.
* Part 'rock' (opaque, 512 DXT1):
  - seven free-standing stacks of different heights (32-68 units: the tallest about four fifths of a game mountain,
    deliberately exaggerated), 15-19 units thick at the foot so each reads at 120 px per plot; tapered, roughly
    rectangular, with stepped ledges where the harder bands stand out and a wave-cut notch at the waterline;
  - one broad, grass-topped stack (44 high, 48 x 27) - a detached fragment of the mother cliff, fully inside the
    plot;
  - two fallen-stack stumps awash (2-3 units above the water);
  - a pale sandy shelf at -4 under them (it reads light teal through the game's water), its rim sinking to -30 along
    a ragged round outline well inside the plot, so no edge or square shows on any side.
  Rock: ochre and cream bands, darker wet feet. Everything rises from z = -6.
* Part 'surf' (blended, 256 DXT5, z +1.3, no depth write): a ring of white surf round the foot of every stack and
  a wider churn round the stumps.
v1 (a cliff slab across the north edge, cut at the east and west edges) is backed up in the M3 scratch folder.
"""
import math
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
import _m3_common as m3  # noqa: E402

NAME = 'hz_nw_twelve_apostles'
# x, y, half-width at the foot, height, rotation (deg), kind: p = pillar, h = headland fragment, s = stump
STACKS = [(-50, 44, 16.0, 44, 15, 'h'),
          (6, 32, 9.5, 68, 20, 'p'), (42, 48, 8.5, 58, -15, 'p'), (-18, 0, 9.0, 55, 35, 'p'),
          (52, 4, 8.5, 48, -25, 'p'), (-48, -34, 8.0, 40, 10, 'p'), (18, -34, 8.0, 46, -5, 'p'),
          (60, -44, 7.0, 32, 40, 'p'),
          (-12, -56, 6.5, 2.5, 0, 's'), (40, -64, 5.0, 2.0, 0, 's')]


def pillar(x, y, w, h, rot, kind, seed):
    if kind == 's':
        prof = [(0, 1.05), (0.5, 1.0), (0.8, 0.9), (1.0, 0.7)]
        s = m3.stack(w, h, prof, seg=7, cap='dome', cap_h=0.25, jitter=0.25, seed=seed, noise=1.0,
                     noise_scale=1 / 3.0)
    else:
        n = 15
        zt = np.linspace(0, 1, n)
        taper = 0.36 if kind == 'p' else 0.12
        sc = 1.08 - taper * zt
        sc = sc * (1 + 0.035 * ((np.arange(n) % 4) == 1))                    # hard bands stand out as ledges
        sc[1] *= 0.86                                                        # wave-cut notch at the waterline
        s = m3.stack(w, h, list(zip(zt, sc)), seg=6 if kind == 'p' else 9, cap='dome',
                     cap_h=0.28 if kind == 'p' else 0.18, jitter=0.1, seed=seed,
                     sx=1.0 if kind == 'p' else 1.5, sy=0.8 if kind == 'p' else 0.85, rot=rot + 30,
                     noise=0.9 if kind == 'p' else 1.6, noise_scale=1 / 5.0)
    s.translate(x, y, 0)
    return s


def foam_texture(size=256):
    """A ring of surf (centre of the texture): dense at the rock, broken streaks outward."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    r = np.hypot(xx - 0.5, yy - 0.5) * 2
    ang = np.arctan2(yy - 0.5, xx - 0.5)
    streak = tk.fbm(tk.p3(r * 8, np.cos(ang) * 3, np.sin(ang) * 3), 1.0, 3, 9).reshape(xx.shape)
    n = tk.fbm(tk.p3(xx * 14, yy * 14), 1.0, 4, 3).reshape(xx.shape)
    a = tk.smoothstep(1.0, 0.5, r) * (0.5 + 0.5 * tk.smoothstep(0.35, 0.7, streak + 0.35 * (1 - r)))
    img = np.zeros((size, size, 4))
    img[..., :3] = tk.C('#f2f6f6') * (0.9 + 0.1 * n)[..., None]
    img[..., 3] = np.clip(a * 0.95, 0, 1)
    return img


def surf_mesh():
    rings = []
    for i, (x, y, w, h, rot, kind) in enumerate(STACKS):
        k_out = {'p': 2.5, 'h': 2.0, 's': 3.4}[kind]
        sx = 1.5 if kind == 'h' else 1.0
        rr = mk.ring(w * 0.5, w * k_out, seg=20, z=1.3)
        rr.v[:, 0] *= sx
        rr.rotate_z(37 * i)
        rr.translate(x, y, 0)
        rings.append(rr)
    m = mk.merge(rings)
    m.v[:, :2] = np.clip(m.v[:, :2], -86, 86)
    m.n = np.tile([0.0, 0.0, 1.0], (m.nvert, 1))
    return m


def build_mesh():
    parts = []
    for i, s in enumerate(STACKS):
        parts.append(pillar(*s, seed=30 + i).colors((0.5, i / 20.0, 0, 1)))
    fl = m3.shelf(80, z_in=-4.0, z_out=-30, seg=40, rings=7, wob=0.14, seed=6, rx=1.05, ry=1.0)
    parts.append(fl.colors((0.0, 0, 0, 1)))
    m = mk.merge(parts)
    m.v[:, :2] = np.clip(m.v[:, :2], -88, 88)
    return m


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    kind = C[:, 0]
    K = len(P)
    z = P[:, 2]
    zz = z + 2.0 * tk.fbm(P, 1 / 15.0, 2, 3)
    edges = [5, 11, 17, 26, 31, 40, 47, 56, 62]
    cols = ['#a87e48', '#cfa25e', '#e2c286', '#c99a58', '#dcb676', '#e8cc94', '#cc9c5a', '#ddb87a', '#e6c88e',
            '#d2a666']
    rock = tk.bands(zz, edges, cols, soft=3.0)
    rock = rock * (0.88 + 0.22 * tk.fbm(P * np.array([1, 1, 0.3]), 1 / 3.0, 3, 5))[:, None]
    rock = tk.mix(rock, tk.C('#4d3b28'), tk.smoothstep(3.0, -0.5, z) * 0.85)               # dark wet feet
    # grass on flat tops (the headland fragment's mostly), a few scrubby tufts on the pillars' caps
    grass = tk.mix(np.tile(tk.C('#7a8c46'), (K, 1)), tk.C('#5f7536'), tk.fbm(P, 1 / 8.0, 3, 11))
    rock = tk.mix(rock, grass, tk.smoothstep(0.7, 0.9, N[:, 2]) * tk.smoothstep(20, 30, z) * 0.9)
    # the shelf: pale sand (light teal through the water), fading to the sea floor's colour before its rim
    rr = np.hypot(P[:, 0], P[:, 1])
    sand = tk.mix(np.tile(tk.C('#c4ecd8'), (K, 1)), tk.C('#a8dcc8'), tk.fbm(P, 1 / 10.0, 3, 41))
    sand = tk.mix(sand, tk.C('#18505c'), tk.smoothstep(42, 72, rr + 22 * (tk.fbm(P, 1 / 18.0, 2, 42) - 0.5)))
    col = tk.mix(sand, rock, tk.smoothstep(0.2, 0.3, kind))
    ao = PROBE.ao(P, N, radius=20, dirs=10, steps=8, strength=0.55)
    return np.clip(col * (0.62 + 0.38 * ao)[:, None], 0, 1)


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=320, ground=-30.0)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    surf = surf_mesh()
    print(mk.budget([m, surf]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('rock', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('surf', surf, NAME + '_surf.dds', kind='blend', emissive=(0.12, 0.12, 0.12))]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_surf.dds': (foam_texture(), 'dxt5')},
                           terrain=['coast', 'sea'], refs=['sugarloaf', 'krakatoa'])


if __name__ == '__main__':
    build()
