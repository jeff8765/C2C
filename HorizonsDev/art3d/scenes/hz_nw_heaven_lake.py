# -*- coding: utf-8 -*-
"""Heaven Lake (Mount Paektu / Changbai): a broad volcanic massif whose summit caldera, ringed by jagged pale peaks,
holds a deep sapphire-blue lake; a thin waterfall leaves through a notch in the rim.

One part (opaque, 512 DXT1): a circular contour mesh (72 spokes; rings on the lake shore, the inner wall, the rim
crest and the outer slope). The lake is the flat centre (z = 21, r < 35), the inner walls rise steeply to a rim crest
of jagged peaks (35-53 units), the outer slopes fall concave to a ragged edge at r = 80 that sinks to z = -4.5.
A notch on the south-south-east rim lets a stream fall down a carved channel towards the camera.
Colours: lake #1e468c in the deep centre to #4682aa at the shore; pale pumice (#c8c3b9) and darker grey-brown lava
on the rim with snow in the gullies; grey-ochre scree, then dark conifer forest at the foot.
Brief: HorizonsDev/staging/AN/art_AN.tsv (hz_nw_heaven_lake): exaggerate the lake's blue against the pale rim.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402
import _m2_common as c2  # noqa: E402

NAME = 'hz_nw_heaven_lake'
TERRAINS = ['taiga', 'rocky', 'tundra']
LAKE_R = 35.0
LAKE_Z = 21.0
CREST_R = 45.0
NOTCH_A = np.radians(-70.0)        # south-south-east


def ang_d(a, b):
    return np.abs((a - b + np.pi) % (2 * np.pi) - np.pi)


def rim_height(a):
    p = tk.p3(np.cos(a) * 2.6, np.sin(a) * 2.6)
    peaks = tk.ridged(p, 1.0, 3, 5).reshape(np.shape(a))
    h = 35 + 18 * peaks ** 1.3
    notch = np.exp(-(ang_d(a, NOTCH_A) / 0.09) ** 2)
    return h - (h - 26.0) * notch


def heights(X, Y):
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    rh = rim_height(a)
    edge = c2.ragged_radius(X, Y, 71, 6, seed=23, lobes=2.4)   # in-game fix 2026-11-13: was 81 +- 7
    # inner wall: lake shore to crest, steep and crumbling
    t_in = np.clip((r - LAKE_R) / (CREST_R - LAKE_R), 0, 1)
    inner = LAKE_Z + (rh - LAKE_Z) * (t_in ** 0.75)
    # outer slope: concave down to the edge
    u = np.clip((r - CREST_R) / (edge - CREST_R), 0, 1)
    outer = rh * (0.6 * (1 - u) ** 2.6 + 0.4 * (1 - u) ** 1.2)
    gul = tk.ridged(tk.p3(np.cos(a) * 6, np.sin(a) * 6, r / 30.0), 1.0, 2, 8).reshape(np.shape(X)) - 0.5
    outer = outer + 5.0 * gul * tk.smoothstep(CREST_R, CREST_R + 6, r) * tk.smoothstep(2, 14, outer)
    outer = outer + 4.0 * (c2.fbm2(X, Y, 1 / 16.0, 3, 12) - 0.5) * tk.smoothstep(2, 10, outer)
    H = np.where(r <= CREST_R, inner, outer)
    H = H + 1.6 * (c2.fbm2(X, Y, 1 / 6.0, 3, 9) - 0.5) * (r > LAKE_R + 0.5) * tk.smoothstep(1, 6, H)
    # the stream channel below the notch, running straight down the slope
    chan = np.exp(-(ang_d(a, NOTCH_A) * r / 2.5) ** 2) * (r > CREST_R - 2)
    H = H - 1.2 * chan * tk.smoothstep(4, 12, H)
    H = np.where(r < LAKE_R, LAKE_Z, H)
    # review 2026-11-13 (r6-3d): sink the off-landmark ground to -34 (was -4.5) - the wonder may stand on a hills
    # plot whose ground falls up to ~30 units towards the plot edge; a -4.5 apron would hang above it
    return np.where(H < 0.6, -34.0, H)


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    nz = N[:, 2]
    # rim: pale pumice and darker grey-brown lava in streaks, snow in the gullies
    lava = tk.smoothstep(0.5, 0.65, tk.fbm(P * np.array([1.0, 1.0, 2.5]), 1 / 9.0, 3, 13))
    rim = tk.mix(np.tile(tk.C('#cbc6bc'), (len(P), 1)), tk.C('#6e625b'), lava * 0.8)
    rim = rim * (0.88 + 0.22 * tk.fbm(P, 1 / 3.0, 2, 4))[:, None]
    gully = tk.ridged(tk.p3(np.cos(a) * 6, np.sin(a) * 6, r / 30.0), 1.0, 2, 8)
    snow = tk.smoothstep(0.35, 0.2, gully) * tk.smoothstep(28, 38, z) * tk.smoothstep(0.2, 0.5, nz)
    rim = tk.mix(rim, tk.C('#f1f3f7'), np.clip(snow, 0, 1) * 0.9)
    # outer slope: grey-ochre scree, then the conifer belt at the foot
    scree = tk.mix(np.tile(tk.C('#8f8470'), (len(P), 1)), tk.C('#a89a7e'), tk.fbm(P, 1 / 7.0, 3, 17))
    scree = tk.mix(scree, tk.C('#5e5550'), tk.smoothstep(0.55, 0.75, gully) * 0.6)    # dark lava ribs
    scree = tk.mix(scree, tk.C('#e9ecf0'), tk.smoothstep(0.3, 0.15, gully) * tk.smoothstep(18, 34, z) * 0.85)
    forest = tk.mix(np.tile(tk.C('#2c4a2f'), (len(P), 1)), tk.C('#1d3420'), tk.fbm(P, 1 / 2.5, 3, 21))
    fz = 14 + 12 * (tk.fbm(P, 1 / 9.0, 3, 22) - 0.5) + 5 * (tk.smoothstep(0.4, 0.2, gully))
    col = tk.mix(forest, scree, tk.smoothstep(fz - 2, fz + 2, z))
    col = tk.mix(col, rim, tk.smoothstep(25, 34, z))
    col = np.where((r < CREST_R)[:, None], rim, col)
    col = tk.mix(col, tk.C('#4b4a3e'), tk.smoothstep(3.5, 0.5, z) * 0.6)              # neutral foot
    # the stream and waterfall below the notch: white falls under the notch, a thinner blue-grey stream below
    chan = np.exp(-(ang_d(a, NOTCH_A) * r / 1.3) ** 2) * (r > CREST_R - 3) * (z > 2)
    fall = tk.smoothstep(12, 24, z)
    chan = chan * (0.55 + 0.45 * fall)
    col = tk.mix(col, tk.mix(np.tile(tk.C('#6f93a8'), (len(P), 1)), tk.C('#e6eef3'), fall), np.clip(chan, 0, 1))
    # the lake: deep sapphire, turquoise shallows
    t = tk.smoothstep(LAKE_R, LAKE_R - 9, r)
    lake = tk.ramp(t, [(0.0, '#5a9cc0'), (0.35, '#3a74b0'), (1.0, '#1c3f88')])
    lake = lake * (0.95 + 0.08 * tk.fbm(P, 1 / 10.0, 2, 31))[:, None]
    is_lake = (r < LAKE_R + 0.2) & (z < LAKE_Z + 0.2)
    ao = PROBE.ao(P, N, radius=26, dirs=10, steps=8, strength=0.75)
    col = col * (0.6 + 0.4 * ao)[:, None]
    col = np.where(is_lake[:, None], lake * (0.85 + 0.15 * ao)[:, None], col)
    return np.clip(col, 0, 1)


def build():
    global PROBE
    levels = np.r_[np.linspace(6, LAKE_R - 6, 4), LAKE_R - 2.5, LAKE_R, np.linspace(LAKE_R + 1.5, CREST_R, 6),
                   np.linspace(CREST_R + 2.5, 76, 18), np.linspace(78, 86, 4)]
    # in-game fix 2026-11-13: off the landmark the ground slopes on down below the game's ground (c2.toe; outermost ring stays at -34)
    m = c2.contour_mesh(lambda X, Y: c2.toe(X, Y, heights(X, Y), rim_last=72), levels, n_theta=72)
    m.crease_normals(48)
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, shader, ss=2)
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    notes = [
        'Exaggerated: the lake\'s blue (deep #1c3f88 against pale pumice) and its size (70 units across, 0.4 plot - the real lake is about 5 km wide in a massif many times larger), the jagged peaks of the rim (up to 53 units) and the steep inner walls.',
        'Compromised: the outflow notch and waterfall face south (towards the camera) - the real one, the Changbai falls, leaves on the north side; the lake is an opaque flat surface, calm and without reflections.',
        'Only the game can tell: whether the lake at z = 21 inside a 35-53-unit rim is seen well enough at the default camera pitch (the near rim hides about a fifth of it in the previewer) and how the dark forest foot sits on rocky and tundra ground.',
    ]
    return c2.finish(NAME, [nifkit.Part('caldera', m, NAME + '.dds')], {NAME + '.dds': (img, 'dxt1')},
                     TERRAINS, refs=('everest', 'kilimanjaro'), notes=notes,
                     btn=dict(terrain='taiga', pitch=48, zoom=1.15, target_z=0.4))


if __name__ == '__main__':
    build()
