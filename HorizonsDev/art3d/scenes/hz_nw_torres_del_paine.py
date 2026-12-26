# -*- coding: utf-8 -*-
"""Torres del Paine: three sheer pale granite towers in a row on a shared ridge, a glacial lake at their foot and,
to the west, the Cuernos - horns of pale granite under caps of dark slate.

One part (opaque, 512 DXT1), three kinds of geometry tagged by vertex colour for baking:
  * ground: a 46 x 46 skirted heightfield - the ridge the towers stand on (east-west across the north half), a scree
    slope falling south to a round lake basin (flat water at z = 2.2 inside a moraine rim), tawny steppe at the edges
    sinking to z = -4.5, and the Cuernos massif on the west with two horn tops;
  * towers: three tall 9-sided columns (taper, slight lean apart, blade-like cross-section 1 : 0.75), heights 95 /
    105 / 88 above the plot (the middle one tallest, as the brief asks), notches between them;
  * the lake is part of the ground heightfield, coloured milky turquoise.
The camera looks north: lake in front, towers behind - the classic view from the lake.
Brief: HorizonsDev/staging/AN/art_AN.tsv (hz_nw_torres_del_paine).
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

NAME = 'hz_nw_torres_del_paine'
TERRAINS = ['tundra', 'taiga', 'plains']
SIZE = 176.0
LAKE = (8.0, -42.0, 27.0, 19.0)       # centre x, y, radius x, radius y
LAKE_Z = 2.2
RIDGE_Y = 22.0
TOWERS = [(-18.0, 27.0, 95.0, 10.0), (6.0, 30.0, 105.0, 10.5), (29.0, 25.0, 88.0, 9.5)]   # x, y, top, radius


def lake_dist(X, Y):
    cx, cy, rx, ry = LAKE
    return np.hypot((X - cx) / rx, (Y - cy) / ry)


def heights(X, Y):
    r = np.hypot(X, Y)
    edge = c2.ragged_radius(X, Y, 80, 7, seed=31, lobes=2.0)
    out = np.clip((edge - r) / 22.0, 0, 1)
    # the ridge: east-west, steep, highest under the towers
    along = np.clip(1 - np.abs(X - 4) / 62.0, 0, 1) ** 0.7
    ridge = 40 * along * np.exp(-((Y - RIDGE_Y) / 17.0) ** 2) * np.where(Y < RIDGE_Y, 1.0, 1.25)
    ridge = np.where(Y > RIDGE_Y, 40 * along * np.exp(-((Y - RIDGE_Y) / 26.0) ** 2), ridge)
    # scree apron south of the ridge down to the lake
    apron = 14 * np.clip((Y + 30) / 50.0, 0, 1) ** 1.2 * along
    # Cuernos massif on the west: two horn tops
    horns = 0.0
    for hx, hy, hz, hr in ((-56.0, 8.0, 60.0, 15.0), (-44.0, -6.0, 50.0, 12.0)):
        dd = np.hypot(X - hx, (Y - hy) * 1.1)
        horns = np.maximum(horns, hz * np.clip(1 - dd / (hr * 2.2), 0, 1) ** 1.6)
    H = np.maximum(np.maximum(ridge, apron), horns)
    H += 3.0 * (c2.ridged2(X, Y, 1 / 11.0, 3, 5) - 0.5) * tk.smoothstep(4, 14, H)
    H = H + 6 * c2.fbm2(X, Y, 1 / 30.0, 2, 8) * out                         # rolling steppe
    H = H * out
    # lake basin: flat water inside a moraine rim
    ld = lake_dist(X, Y)
    rim = 4.0 * np.exp(-((ld - 1.12) / 0.18) ** 2)
    H = np.where(ld < 1.0, LAKE_Z, np.maximum(H, rim * (ld > 1.0)))
    # review 2026-11-13 (r6-3d): sink the off-landmark ground to -34 (was -4.5) - the wonder may stand on a hills
    # plot whose ground falls up to ~30 units towards the plot edge; a -4.5 apron would hang above it
    # rim fix 2026-11-13 (M3, after in-game pictures showed a stepped outline with vertical sides): the -34 is kept,
    # but reached on a slope beyond the ragged outline instead of by a one-cell drop from every low grid point
    dive = np.clip((r - (edge - 8.0)) / 14.0, 0, 1) ** 1.5
    H = np.where(ld >= 1.0, H * (1 - dive) - 34.0 * dive, H)
    return H


def tower(x, y, top, rad, seed):
    m = mk.column(rad, top, seg=9, rings=9, taper=0.62, jitter=0.1, bend=0.02, seed=seed, cap='dome', cap_h=0.9,
                  z0=18.0)
    m.v[:, 1] *= 0.75                                         # blade-like: wider east-west than north-south
    m.translate(x, y, 0)
    return m.crease_normals(40)


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    nz = N[:, 2]
    is_tower = C[:, 0] > 0.5
    # granite: pale grey-pink with dark vertical cracks
    crack = tk.ridged(P * np.array([1.0, 1.0, 0.12]), 1 / 3.5, 2, 61)
    gran = tk.mix(np.tile(tk.C('#cfc3b8'), (len(P), 1)), tk.C('#b5a89d'), tk.fbm(P, 1 / 6.0, 3, 3))
    gran = tk.mix(gran, tk.C('#4e4743'), tk.smoothstep(0.78, 0.92, crack) * 0.85)
    # ground: grey scree, steppe, Cuernos dark caps
    scree = tk.mix(np.tile(tk.C('#8a8580'), (len(P), 1)), tk.C('#a19b94'), tk.fbm(P, 1 / 5.0, 3, 9))
    steppe = tk.mix(np.tile(tk.C('#a08a5e'), (len(P), 1)), tk.C('#b29c6c'), tk.fbm(P, 1 / 9.0, 3, 11))
    shrub = tk.smoothstep(0.55, 0.72, tk.fbm(P, 1 / 6.0, 3, 15)) * tk.smoothstep(16, 6, z)
    steppe = tk.mix(steppe, tk.C('#4a5a38'), shrub * 0.75)
    steppe = tk.mix(steppe, tk.C('#7d7562'), tk.smoothstep(3.5, 0.5, z) * 0.6)        # neutral rim
    ground = tk.mix(steppe, scree, tk.smoothstep(9, 18, z))
    # the Cuernos: pale granite below, black slate caps above z ~ 36
    west = tk.smoothstep(-30, -40, x)
    cap = tk.smoothstep(34, 38, z + 3 * (tk.fbm(P, 1 / 8.0, 2, 4) - 0.5))
    corn = tk.mix(gran, tk.C('#3b3532'), cap)
    ground = tk.mix(ground, corn, west * tk.smoothstep(14, 22, z))
    # granite at the ridge crest under the towers
    ground = tk.mix(ground, tk.C('#7f7872'), tk.smoothstep(26, 36, z) * (1 - west))
    # small hanging glacier on the ridge's south slope between the towers
    gl = tk.smoothstep(7, 3, np.hypot((x + 6) / 1.6, y - 12)) * tk.smoothstep(18, 24, z) * tk.smoothstep(0.3, 0.5, nz)
    gl = gl * tk.smoothstep(0.35, 0.55, tk.fbm(P, 1 / 4.0, 2, 66) + 0.1)
    ground = tk.mix(ground, tk.C('#c9d6e0'), gl * 0.85)
    # lake: milky turquoise, darker in the middle, pale shore line
    ld = lake_dist(x, y)
    water = tk.mix(np.tile(tk.C('#6fb9b4'), (len(P), 1)), tk.C('#3f8f97'), tk.smoothstep(0.2, 0.9, 1 - ld))
    ground = tk.mix(ground, water, tk.smoothstep(1.02, 0.97, ld) * (z < LAKE_Z + 0.4))
    ground = tk.mix(ground, tk.C('#b4aea4'), tk.smoothstep(0.95, 1.02, ld) * tk.smoothstep(1.25, 1.1, ld) * 0.6)
    col = np.where(is_tower[:, None], gran, ground)
    # snow on ledges and tower tops, and on the Cuernos tops
    snow = tk.smoothstep(0.8, 0.92, nz) * tk.smoothstep(46, 56, z) * (1 - is_tower)
    snow = np.maximum(snow, tk.smoothstep(0.45, 0.6, nz) * is_tower * tk.smoothstep(70, 80, z))
    col = tk.mix(col, tk.C('#f3f5f8'), snow * 0.9)
    ao = PROBE.ao(P, N, radius=30, dirs=10, steps=8, strength=0.7)
    col = col * (0.6 + 0.4 * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    X, Y = mk.field(46, 46, SIZE)
    g = mk.heightfield(heights(X, Y), SIZE, skirt=4.5, uv=False).crease_normals(55)
    g.colors((0, 0, 0, 1))
    tw = [tower(x, y, top, rad, 50 + i).colors((1, 0, 0, 1)) for i, (x, y, top, rad) in enumerate(TOWERS)]
    m = mk.merge([g] + tw)
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    notes = [
        'Exaggerated: the towers - three separate 9-sided columns 88-105 units high (114 with the caps) and only about 20 wide (about 5:1 above the ridge), standing apart with clear gaps; the granite kept pale against the darker scree so the three fingers read even on light ground.',
        'Compromised: the real Torres stand behind a moraine and the lake (Laguna Torres) is small and grey-green; the Cuernos actually lie south of the Torres - here they sit west on the same plot to show the dark-capped horns beside the towers.',
        'Only the game can tell: whether three thin towers survive the game\'s default zoom without shimmering (they are 12-14 px wide in the previewer) and how the lake at z = 2.2 meets bumpier terrain.',
    ]
    return c2.finish(NAME, [nifkit.Part('torres', m, NAME + '.dds')], {NAME + '.dds': (img, 'dxt1')},
                     TERRAINS, refs=('everest', 'fuji'), notes=notes,
                     btn=dict(terrain='plains', pitch=20, zoom=1.0, target_z=0.5))


if __name__ == '__main__':
    build()
