# -*- coding: utf-8 -*-
"""Open-Sky Fields (batch WT, IMPROVEMENT_HZ_OPEN_SKY_FIELDS) - tile improvement on FLAT green Mars.

Row brief (art_WT.tsv): open fields in long strips (gold grain, green potato rows, brown fallow) with a hedge windbreak
along one side and a small machine shed; no dome; one plot; soft blended ground, no plot-sized plate.

What stands on the plot: a soft blended ground sheet (z 2.5) of long east-west strips - ripe gold grain, green potato
rows, young green barley, brown furrowed fallow, a strip of pale stubble behind a small harvester - with narrow grass
margins between them where the terrain shows; a dark hedge windbreak along the north side and a small corrugated
machine shed by it. Neighbours (the coordinator: no grid): the strip pattern repeats every 180 units in both
directions, so strips run on into the next plot east or west, but each strip ends at its own distance from the plot
edge (edge_mask: the same indentations on opposite edges) - alone the field block has ragged, staggered strip ends,
side by side the strips continue with staggered gaps like a real strip-field system. The Steppe Farmstead it grows
into is the bigger, busier picture (barns, paddock, animals). Budget: about 800 triangles, one 512 x 512 DXT5
texture (512: the plot-filling sheet carries crop rows about 1.5 units apart, 2 texels per unit).

    python scenes\\hz_impr_open_sky_fields.py [quick|full|stage]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_open_sky_fields'
BATCH = 'WT'
HALF = 93.0
MASK_SEED = 76                 # edge profiles: corners partly filled, bays at -11 / +13

A = G.Atlas(512)
A.add('decal', 0, 0, 384, 384, pad=4)
A.grid(['hedge', 'shed_wall', 'shed_end', 'shed_roof', 'harv_body', 'harv_cab', 'harv_bar', 'stone',
        'stone_dark', 'fascia'], 384, 0, 2, 64)
A.paint('hedge', G.p_foliage('#2f4c26', 4, light=0.15))
A.paint('shed_wall', G.p_corrugated('#8f9a96', 5, ribs=20, door=(0.30, 0.70, 0.25)))
A.paint('shed_end', G.p_corrugated('#8f9a96', 6, ribs=16))
A.paint('shed_roof', G.p_corrugated('#5a6064', 7, ribs=14))
A.paint('harv_body', G.p_flat('#c9a22e', 0.06, 8))
A.paint('harv_cab', G.p_glass)
A.paint('harv_bar', G.p_flat('#585e60', 0.06, 9))
A.paint('stone', G.p_stone())
A.paint('stone_dark', G.p_flat('#3b3833', 0.05, 10))
A.paint('fascia', G.p_flat('#e3ddd0', 0.03, 11))

B = G.Builder()

# ---------------------------------------------------------------- the strips (one period of 180 in y)
# (lower edge y, kind, colours) - kinds: grain, rows, young, fallow; edges wander a little with x (periodic in x)
STRIPS = [(-90, 'grain', ('#c9a63e', '#b8933a')), (-75, 'rows', ('#3f7a2e', '#4e8a34')), (-62, 'fallow', ('#6a4d32', None)),
          (-50, 'young', ('#93ad48', '#86a33f')), (-36, 'grain', ('#d1ae44', '#c09c3c')), (-20, 'rows', ('#447f30', '#3a7029')),
          (-8, 'stubble', ('#cdbf86', '#b9a970')), (4, 'grain', ('#c9a63e', '#b8933a')), (18, 'fallow', ('#5f452d', None)),
          (30, 'rows', ('#3f7a2e', '#4e8a34')), (44, 'young', ('#93ad48', '#86a33f')), (57, 'grain', ('#d1ae44', '#c09c3c')),
          (72, 'rows', ('#447f30', '#3a7029'))]
X, Y = G.decal_points(A, 'decal', HALF)
P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
wav = 1.6 * np.sin(2 * np.pi * X / 180.0 + 0.7) + 0.8 * np.sin(4 * np.pi * X / 180.0 + 2.1)      # periodic in x
Yw = Y + wav
Yp = (Yw + 90.0) % 180.0 - 90.0                                    # the strip pattern repeats every 180 in y
edges = [s[0] for s in STRIPS] + [90.0]
fine = tk.fbm(P, 1 / 1.3, 2, 31).reshape(X.shape)
mid = G.tile_noise(X, Y, 1 / 9.0, 2, 32)
rgb = np.zeros(X.shape + (3,))
a = np.zeros(X.shape)
for i, (y0, kind, (c1, c2)) in enumerate(STRIPS):
    y1 = edges[i + 1]
    inside = (Yp >= y0) & (Yp < y1)
    t = (Yp - y0) / (y1 - y0)                                     # 0..1 across the strip
    margin = tk.smoothstep(0.0, 0.10, t) * tk.smoothstep(1.0, 0.90, t)          # grass margins between strips
    if kind == 'grain':
        col = C(c1) * (0.82 + 0.3 * fine)[..., None]
        col = G.lay(col, c2, (np.modf(Yp * 1.1 + 0.4 * mid)[0] < 0.3) * 0.5)
    elif kind == 'stubble':
        col = C(c1) * (0.85 + 0.25 * fine)[..., None]
        col = G.lay(col, c2, (np.modf(Yp * 0.7)[0] < 0.25) * 0.6)
    elif kind == 'fallow':
        col = C(c1) * (0.8 + 0.3 * fine)[..., None]
        col = col * (1 - 0.22 * (np.modf(Yp * 0.75)[0] < 0.4))[..., None]
    else:
        soil = C('#4b3926') * (0.85 + 0.3 * fine)[..., None]
        on = np.abs(np.modf(Yp / 1.6)[0] - 0.5) < (0.26 if kind == 'rows' else 0.34) + 0.08 * (mid - 0.5)
        plant = np.where((np.floor(X / 2.0) % 2 == 0)[..., None], C(c1), C(c2))
        col = np.where(on[..., None], plant * (0.82 + 0.3 * fine)[..., None], soil)
    sel = inside[..., None]
    rgb = np.where(sel, col, rgb)
    a = np.where(inside, 0.86 * margin, a)
# the block's outline: staggered strip ends and bays (identical on opposite edges), a ragged soft fade
# east / west: every strip ends at its own distance from the plot edge (the same on both sides, so strips run on
# into the neighbour wherever the offset is high); north / south: the edge profile; ragged by a little noise
sidx = np.zeros(X.shape, np.int64)
for i, (y0, kind, cols) in enumerate(STRIPS):
    sidx = np.where(Yp >= y0, i, sidx)
off = np.array([0.9, -0.6, 0.3, 1.0, -1.0, 0.6, -0.2, 1.0, -0.8, 0.4, 0.95, -0.5, 0.15])[sidx]
rag = 3.0 * (tk.fbm(P, 1 / 3.0, 2, 33).reshape(X.shape) - 0.5)
mx = tk.smoothstep(0, 8.0, (90.0 - np.abs(X)) + 26.0 * off - 6.0 + rag)
my = tk.smoothstep(0, 10.0, (90.0 - np.abs(Y)) + 22.0 * G.edge_profile(X, MASK_SEED + 1) - 5.0 + rag)
a = a * np.minimum(mx, my)
# stubble behind the harvester is the 'stubble' strip; the harvester stands on the grain strip just above it
HX, HY = -18.0, 9.5

# ---------------------------------------------------------------- hedge windbreak, machine shed, harvester
G.hedge(B, A, 'buildings', [(-78, 80), (-40, 83), (0, 81), (36, 84), (74, 80)], 7.0, 4.6, 'hedge', seed=5, step=6.0)
G.house(B, A, 58, 64, 0, 14.0, 9.0, 5.4, 8.4, ('shed_wall', 'shed_end'), 'shed_roof', porch=None, chimney=None,
        stone='stone')
B.set_frame(HX, HY, 0)
G.box(B, A, 'buildings', 0, 0, 7.0, 3.8, 1.0, 4.6, 'harv_body', 'harv_body', faces='nsewt', base=G.BASE, under='harv_bar', zb=G.ZB)
G.box(B, A, 'buildings', 1.4, 0, 2.6, 2.6, 4.6, 6.6, 'harv_cab', 'harv_body', faces='nsewt')
G.box(B, A, 'buildings', 4.4, 0, 1.4, 8.0, 1.2, 2.4, 'harv_bar', 'harv_bar', faces='nsewt', base=G.BASE, under='harv_bar', zb=G.ZB)
B.set_frame()

# shadows and the shed's yard on the sheet
vis, ao, inside = G.sun_shadow([B.mesh('buildings')], X, Y, 2.5)
shade_a = np.clip(0.48 * (1 - vis) + 0.30 * (1 - ao), 0, 0.55)
rgb, a = G.over(np.broadcast_to(C('#1a200f'), rgb.shape), shade_a, rgb, a)
a = a * tk.smoothstep(HALF, HALF - 5.0, np.maximum(np.abs(X), np.abs(Y)))
A.put('decal', np.concatenate([rgb, a[..., None]], -1))
B.add_mesh('ground', G.square_decal_mesh(HALF, 2.5, A, 'decal', n=16), local=False)

PARTS = [('buildings', 'opaque', {}), ('ground', 'blend', {})]
NOTES = ('Open-Sky Fields: plot-filling blended sheet of 13 long E-W strips (grain, potato rows, young barley, fallow, '
         'stubble) with grass margins, repeating every 180 units, staggered ragged strip ends (edge_mask); hedge '
         'windbreak on the north, corrugated machine shed, a small harvester. Solids run down to z = -20.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, terrains=('green_mars',), notes=NOTES)
        G.review(NAME, 'green_mars')
    else:
        G.quick(NAME, B, A, PARTS, dist=330)
