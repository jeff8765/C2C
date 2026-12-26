# -*- coding: utf-8 -*-
"""Boreal Woodland (batch WT, IMPROVEMENT_HZ_BOREAL_WOODLAND) - tile improvement on green Mars / green Moon.

Row brief (art_WT.tsv): a sparse boreal wood - slender larches (some golden), a few birches and dark pines, mossy
ground between them, irregular edges that fade into the terrain; one plot; reads as a young cold forest, not a
jungle; soft blended ground, no plot-sized plate.

What stands on the plot: about fifty trees - slender two-tier larches (light green, a third of them autumn gold),
dark three-tier pines and white-stemmed birches with upright oval crowns - well apart, so the floor shows between
them: a soft blended sheet (z 2.5) of moss green and brown needle litter with the trees' own sun shadows (the game's
sun, east-south-east). Trunks run on down to z = -20. Neighbours: tree positions, floor pattern and shadows repeat
every 180 units (wrap_scatter, tile_noise, shadows cast from the wrapped neighbours too), and the wood thins out
toward an indented outline whose bays are the same on opposite edges (edge_mask), with a few clearings inside - a
block of woodland plots reads as one forest with glades. Not a jungle: no broad leaves, no dense canopy.
The Sol map has no hills on Mars or the Moon (ENGINE_FACTS_R8_WORLD; C2C_Sol.py 680-715).
Version 2 (game frames 2026-11-15): the trees were tiny beside the game's own forests - now about 1.45 times taller
and broader (larches 28-36), 46 of them, wider apart. Budget: about 2,200 triangles, one 256 x 256 DXT5 texture.

    python scenes\\hz_impr_boreal_woodland.py [quick|full|stage]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import meshkit as mk  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_boreal_woodland'
BATCH = 'WT'
HALF = 93.0
MASK_SEED = 50                 # edge profiles (corners 0.36 / 0.54, bays at -13 and -42): no X, no lattice of holes

A = G.Atlas(256)
A.add('decal', 0, 0, 160, 160, pad=4)
A.grid(['larch', 'larch_gold', 'pine', 'birch', 'trunk', 'bark_birch'], 160, 0, 2, 48)
A.paint('larch', G.p_foliage('#7d9a44', 1, light=0.35))
A.paint('larch_gold', G.p_foliage('#c49a36', 2, light=0.35))
A.paint('pine', G.p_foliage('#2c472b', 3, light=0.30))
A.paint('birch', G.p_foliage('#8aa84a', 4, light=0.40))
A.paint('trunk', G.p_flat('#5a4634', 0.08, 5))
A.paint('bark_birch', G.p_bark_birch)

B = G.Builder()

# ---------------------------------------------------------------- the density field (tileable)
X, Y = G.decal_points(A, 'decal', HALF)
P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
M = G.edge_mask(X, Y, MASK_SEED, depth=24.0, cut=6.0, soft=16.0)
D = M * tk.smoothstep(0.30, 0.44, G.tile_noise(X, Y, 1 / 30.0, 2, 48))          # glades inside


def D_at(x, y):
    ix = min(max(int((x + HALF) / (2 * HALF) * X.shape[1]), 0), X.shape[1] - 1)
    iy = min(max(int((HALF - y) / (2 * HALF) * X.shape[0]), 0), X.shape[0] - 1)
    return float(D[iy, ix])


# ---------------------------------------------------------------- the trees (positions repeat every 180)
TREES = G.wrap_scatter(46, 13.0, 29, inside=lambda x, y: G.h1(int(x * 11 + y * 7) % 991, 9) < D_at(x, y) * 1.15)
trees = []
for k, (x, y) in enumerate(TREES):
    m = D_at(x, y)
    s = 0.72 + 0.28 * m                                   # smaller toward the edge of the wood
    u = G.h1(k, 13)
    if u < 0.50:                                          # larch: slender, two tiers; a third of them golden
        cell = 'larch_gold' if G.h1(k, 14) < 0.34 else 'larch'
        h, r = (28 + 8 * G.h1(k, 15)) * s, (4.5 + 1.0 * G.h1(k, 16)) * s
        G.cone_tree(B, A, x, y, h, r, cell, 'trunk', seed=k, tiers=2, seg=6, trunk_r=0.45, base_z=h * 0.22, wob=0.16)
    elif u < 0.80:                                        # pine: dark, three tiers, a little broader
        h, r = (24 + 7 * G.h1(k, 17)) * s, (5.8 + 1.1 * G.h1(k, 18)) * s
        G.cone_tree(B, A, x, y, h, r, 'pine', 'trunk', seed=k, tiers=3, seg=6, trunk_r=0.55, base_z=h * 0.16, wob=0.12)
    else:                                                 # birch: white stem, upright oval crown
        h, r = (22 + 6 * G.h1(k, 19)) * s, (4.2 + 0.8 * G.h1(k, 20)) * s
        G.birch(B, A, x, y, h, r, 'birch', 'bark_birch', seed=k)
    trees.append((x, y))

# ---------------------------------------------------------------- the forest floor
moss = G.mix_rgb(C('#3f5d2b'), C('#6d8a3b'), tk.smoothstep(0.40, 0.62, G.tile_noise(X, Y, 1 / 7.0, 3, 61)))
litter = tk.smoothstep(0.55, 0.62, G.tile_noise(X, Y, 1 / 5.0, 3, 62))
floor = G.mix_rgb(moss, C('#6e5434'), litter * 0.85) * (0.86 + 0.28 * tk.fbm(P, 1 / 1.5, 2, 63).reshape(X.shape))[..., None]
floor_a = 0.72 * tk.smoothstep(0.08, 0.50, D * (0.75 + 0.5 * G.tile_noise(X, Y, 1 / 11.0, 2, 64)))
# shadows of the trees, including those of the wrapped neighbours (a block of woodland has no seams in its shade)
tm = B.mesh('buildings')
copies = []
for dx in (-G.PLOT, 0.0, G.PLOT):
    for dy in (-G.PLOT, 0.0, G.PLOT):
        c = mk.Mesh(tm.v + np.array([dx, dy, 0.0]), tm.f)
        copies.append(c)
vis, ao, inside = G.sun_shadow(copies, X, Y, 2.5, res=420, extent=(-HALF - 30, HALF + 30, -HALF - 30, HALF + 30))
shade_a = np.clip(0.48 * (1 - vis) + 0.30 * (1 - ao), 0, 0.6) * tk.smoothstep(0.0, 0.3, D + 0.2)
rgb, a = G.over(np.broadcast_to(C('#18200f'), floor.shape), shade_a, floor, floor_a)
a = a * tk.smoothstep(HALF, HALF - 5.0, np.maximum(np.abs(X), np.abs(Y)))
A.put('decal', np.concatenate([rgb, a[..., None]], -1))
B.add_mesh('ground', G.square_decal_mesh(HALF, 2.5, A, 'decal', n=12), local=False)

PARTS = [('buildings', 'opaque', {}), ('ground', 'blend', {})]
NOTES = ('Boreal Woodland: ~50 trees (larches, a third golden; pines; birches) on a blended moss / needle-litter floor '
         'with their own sun shadows; tileable every 180 units (positions, floor, shadows) with an indented outline '
         '(edge_mask) and glades. Trunks run down to z = -20.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, notes=NOTES)
        G.review(NAME, 'green_mars')
    else:
        G.quick(NAME, B, A, PARTS, dist=330, target_z=8.0)
