# -*- coding: utf-8 -*-
"""Tundra Meadow (batch WT, IMPROVEMENT_HZ_TUNDRA_MEADOW) - tile improvement on green Mars / green Moon.

Row brief (art_WT.tsv): a tundra meadow - knee-high tussocks of sedge and grass, small clumps of white and yellow
flowers, a few dwarf willows, low and soft at the edges so that it blends into the green terrain; one plot; no
buildings; soft blended ground, no plot-sized plate.

What stands on the plot: a soft blended ground sheet (z 2.5) of pale sedge green and straw, mottled, with the dark
hollows between tussocks and hundreds of small white and yellow flower clumps; on it about 150 tussocks (two
camera-facing cutout cards each: sedge blades, some with white or yellow flower heads) and seven dwarf willows (low
grey-green round bushes on short stems that run on down to z = -20). Everything thins out and gets lower toward an
indented, irregular outline. Neighbours: like the Pioneer Soil Crust it grows into, the sheet's patterns and the
tussocks' positions repeat every 180 units (tile_noise, wrap_scatter) and the outline's indentations are the same on
opposite edges (edge_mask), so a block of meadow plots reads as one meadow with a few bays, not as tiles. The Sol
map has no hills on Mars or the Moon (ENGINE_FACTS_R8_WORLD; C2C_Sol.py 680-715): green plots are flat to +-2 units.
Version 2 (game frames 2026-11-15: nearly invisible at default zoom): warmer straw sheet at alpha 0.86, twice the
flowers, tussocks 30 percent larger. Budget: about 1,600 triangles, one 512 x 512 DXT5 texture (512: flower clumps of
1-2 units, 2 texels per unit).

    python scenes\\hz_impr_tundra_meadow.py [quick|full|stage]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_tundra_meadow'
BATCH = 'WT'
HALF = 93.0
MASK_SEED = 122                # edge profiles: bays off-centre (see the crust)

A = G.Atlas(512)
A.add('decal', 0, 0, 384, 384, pad=4)
A.grid(['tuft_sedge', 'tuft_straw', 'tuft_white', 'tuft_yellow', 'willow', 'stem'], 384, 0, 2, 64)
A.paint('tuft_sedge', G.p_tuft(['#b4bd70', '#a2ae5e', '#c4c47e', '#94a352'], seed=1, blades=13))
A.paint('tuft_straw', G.p_tuft(['#d2c27d', '#c0b06a', '#b8b673', '#ddd08e'], seed=2, blades=12))
A.paint('tuft_white', G.p_tuft(['#93a656', '#a5b264', '#86994a'], seed=3, blades=10, flowers='#f4f2ea', flower_amount=0.7))
A.paint('tuft_yellow', G.p_tuft(['#93a656', '#a5b264', '#86994a'], seed=4, blades=10, flowers='#ead23e', flower_amount=0.7))
A.paint('willow', G.p_foliage('#71885a', 5, light=0.5))          # silvery grey-green, lighter on top: a bush, not a boulder
A.paint('stem', G.p_flat('#6b5a44', 0.08, 6))

B = G.Builder()


# ---------------------------------------------------------------- the density field (tileable), used by everything
X, Y = G.decal_points(A, 'decal', HALF)
P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
M = G.edge_mask(X, Y, MASK_SEED, depth=16.0, cut=4.0, soft=14.0)
big = G.tile_noise(X, Y, 1 / 34.0, 2, 41)
D = M * np.clip(0.85 + 0.8 * (big - 0.5), 0.35, 1)
D = D * tk.smoothstep(0.26, 0.36, G.tile_noise(X, Y, 1 / 28.0, 2, 48))    # small interior clearings (tileable)


def D_at(x, y):
    ix = min(max(int((x + HALF) / (2 * HALF) * X.shape[1]), 0), X.shape[1] - 1)
    iy = min(max(int((HALF - y) / (2 * HALF) * X.shape[0]), 0), X.shape[0] - 1)
    return float(D[iy, ix])


# ---------------------------------------------------------------- tussocks and willows (positions repeat every 180)
WILLOWS = G.wrap_scatter(10, 28.0, 17, inside=lambda x, y: D_at(x, y) > 0.75 and np.hypot(x, y) < 80)
for k, (x, y) in enumerate(WILLOWS):
    r = 2.1 + 1.2 * G.h1(k, 3)
    G.round_tree(B, A, x, y, 3.0 + 0.8 * r, r, 'willow', 'stem', part='buildings', seed=k, seg=7, rings=4, squash=0.5,
                 trunk_r=0.4, amp=0.30)
TUFTS = G.wrap_scatter(150, 7.0, 23, inside=lambda x, y: G.h1(int(x * 7 + y * 13) % 997, 5) < D_at(x, y) and
                       all(np.hypot(x - wx, y - wy) > 4.5 for wx, wy in WILLOWS))
kinds = ['tuft_sedge'] * 5 + ['tuft_straw'] * 3 + ['tuft_white', 'tuft_yellow']
for k, (x, y) in enumerate(TUFTS):
    m = D_at(x, y)
    s = (0.65 + 0.35 * m) * (0.85 + 0.3 * G.h1(k, 7))
    a0 = -55 + 30 * G.h1(k, 8)
    G.cards(B, A, 'tufts', x, y, 5.4 * s, 8.0 * s, kinds[k % len(kinds)], angles=(a0, a0 + 75), z0=-1.0)   # the sheet (z 2.5) is the visible ground

# ---------------------------------------------------------------- the ground sheet
mott = G.tile_noise(X, Y, 1 / 6.0, 3, 42)
sedge = G.mix_rgb(C('#9c9248'), C('#c8b266'), tk.smoothstep(0.40, 0.62, mott))           # v2 (game frames): warmer straw, set apart from the grass
sedge = sedge * (0.86 + 0.28 * tk.fbm(P, 1 / 1.6, 2, 43).reshape(X.shape))[..., None]
hollow = tk.fbm(P, 1 / 2.2, 3, 44).reshape(X.shape) < 0.38                              # dark hollows between tussocks
sedge = np.where(hollow[..., None], sedge * 0.62, sedge)
sheet_a = 0.86 * tk.smoothstep(0.10, 0.55, D * (0.7 + 0.6 * G.tile_noise(X, Y, 1 / 12.0, 2, 45)))
rgb, a = sedge, sheet_a


def flower_spots(n, colours, seed, rmin=0.35, rmax=0.8, cluster=4):
    r2 = np.random.default_rng(seed)
    col = np.zeros(X.shape + (3,))
    al = np.zeros(X.shape)
    placed = 0
    for _ in range(n * 30):
        if placed >= n:
            break
        c0 = r2.uniform(-86, 86, 2)
        ix = min(int((c0[0] + HALF) / (2 * HALF) * X.shape[1]), X.shape[1] - 1)
        iy = min(int((HALF - c0[1]) / (2 * HALF) * X.shape[0]), X.shape[0] - 1)
        if r2.random() > D[iy, ix]:
            continue
        cc = C(colours[r2.integers(len(colours))])
        for j in range(cluster):
            q = c0 + r2.normal(0, 1.2, 2)
            rad = r2.uniform(rmin, rmax)
            dd = np.hypot(X - q[0], Y - q[1])
            m = tk.smoothstep(rad, rad - 0.3, dd)
            col = np.where((m > al)[..., None], cc * r2.uniform(0.9, 1.05), col)
            al = np.maximum(al, m)
        placed += 1
    return col, al


fl_c, fl_a = flower_spots(420, ['#f2f0e6', '#ece9dd', '#e8cf3a', '#dcc030', '#f2f0e6'], 51)
rgb, a = G.over(fl_c, fl_a * 0.95, rgb, a)
vis, ao, inside = G.sun_shadow([B.mesh('buildings')], X, Y, 2.5)
shade_a = np.clip(0.42 * (1 - vis) + 0.30 * (1 - ao), 0, 0.5)
rgb, a = G.over(np.broadcast_to(C('#1d2210'), rgb.shape), shade_a, rgb, a)
a = a * tk.smoothstep(HALF, HALF - 5.0, np.maximum(np.abs(X), np.abs(Y)))
A.put('decal', np.concatenate([rgb, a[..., None]], -1))
B.add_mesh('ground', G.square_decal_mesh(HALF, 2.5, A, 'decal', n=16), local=False)

PARTS = [('buildings', 'opaque', {}), ('tufts', 'cutout', {}), ('ground', 'blend', {})]
NOTES = ('Tundra Meadow: plot-filling blended sheet (sedge green / straw mottling, dark hollows, white and yellow '
         'flower clumps), ~150 tussocks as camera-facing cutout card pairs (some flowering), 7 dwarf willows; tileable '
         'every 180 units with an indented outline (edge_mask). Solids run down to z = -20.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, notes=NOTES)
        G.review(NAME, 'green_mars')
    else:
        G.quick(NAME, B, A, PARTS, dist=330)
