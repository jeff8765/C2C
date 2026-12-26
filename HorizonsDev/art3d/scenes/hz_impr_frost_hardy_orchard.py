# -*- coding: utf-8 -*-
"""Frost-Hardy Orchard (batch WT, IMPROVEMENT_HZ_FROST_HARDY_ORCHARD) - tile improvement on green Mars / green Moon.

Row brief (art_WT.tsv): an orchard of low, rounded dwarf fruit trees in neat rows with a hedge windbreak on one side
and a small packing shed; one plot; trees clearly smaller and rounder than the live plantation palms; soft blended
ground, no plot-sized plate.

What stands on the plot: about 55 dwarf apple trees (round lumpy crowns about 7 across and 8-9 high, dark green
speckled with red fruit, on short trunks that run on down to z = -20) in seven rows turned 6 degrees off east-west,
the rows of different lengths and with a few gaps, so the orchard's outline is ragged, never a rectangle; a dark
hedge windbreak along the north side (the far side for the game camera, so it frames the rows); a small timber packing
shed with stacked crates in the south-east corner. A soft blended ground sheet carries bare soil strips under the
rows, the trees' sun shadows and a worn yard at the shed; between the rows the terrain's own grass shows. The Sol map
has no hills on Mars or the Moon (ENGINE_FACTS_R8_WORLD; C2C_Sol.py 680-715). Budget: about 2,900 triangles, one
256 x 256 DXT5 texture.

    python scenes\\hz_impr_frost_hardy_orchard.py [quick|full|stage]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_frost_hardy_orchard'
BATCH = 'WT'
R_DECAL = 80.0
ROT = 6.0

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['crown', 'crown_b'], 128, 0, 2, 64)                                   # 64: the fruit must read at game zoom
A.grid(['hedge', 'trunk', 'shed_wall', 'shed_end', 'shed_roof', 'crate', 'stone', 'stone_dark',
        'fascia', 'young'], 128, 64, 4, 32)
A.paint('crown', G.p_foliage('#4b7a2c', 1, light=0.35, fruit='#cc2f26', fruit_density=0.75, fruit_size=0.15))
A.paint('crown_b', G.p_foliage('#567f30', 2, light=0.35, fruit='#d8402a', fruit_density=0.65, fruit_size=0.15))
A.paint('young', G.p_foliage('#6a8f3a', 3, light=0.3))
A.paint('hedge', G.p_foliage('#2f4c26', 4, light=0.15))
A.paint('trunk', G.p_flat('#5b4634', 0.08, 5))
A.paint('shed_wall', G.p_wall_long('#9b6b3e', n=6, seed=6, windows=((0.40, 0.60),), plinth=0.86))
A.paint('shed_end', G.p_wall_end('#9b6b3e', seed=6, eave_v=0.45))
A.paint('shed_roof', G.p_corrugated('#5d6468', 7, ribs=14))
A.paint('crate', G.p_wall_long('#b08a55', n=4, seed=8, windows=(), plinth=1.0))
A.paint('stone', G.p_stone())
A.paint('stone_dark', G.p_flat('#3b3833', 0.05, 9))
A.paint('fascia', G.p_flat('#e3ddd0', 0.03, 10))

B = G.Builder()
ca, sa = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))


def orchard_xy(u, v):
    """(along the row, across the rows) -> world (x, y): the rows turned ROT degrees."""
    return u * ca - v * sa, u * sa + v * ca


# ---------------------------------------------------------------- the rows (ragged ends, a few gaps)
ROWS = [  # v (across), u start, u end
    (-46, -38, 52), (-31, -55, 44), (-16, -50, 58), (-1, -58, 50), (14, -48, 60), (29, -56, 38), (44, -30, 46)]
SPACING = 10.5
trees = []
for i, (v, u0, u1) in enumerate(ROWS):
    n = int((u1 - u0) // SPACING) + 1
    for j in range(n):
        u = u0 + j * SPACING + (1.5 * (G.h1(i * 31 + j, 3) - 0.5))
        if G.h1(i * 17 + j * 5, 4) < 0.07:                     # a missing tree now and then
            continue
        x, y = orchard_xy(u, v + 0.8 * (G.h1(i * 7 + j, 5) - 0.5))
        if x > 40 and y < -36:                                 # the shed's corner
            continue
        young = (j == 0 or j == n - 1) and G.h1(i * 3 + j, 6) < 0.45     # replanted at the row ends: smaller
        trees.append((x, y, young, i * 100 + j))
for (x, y, young, k) in trees:
    r = (2.4 if young else 3.4) + 0.4 * G.h1(k, 7)
    h = (5.6 if young else 8.0) + 0.8 * G.h1(k, 8)
    cell = 'young' if young else ('crown' if G.h1(k, 9) < 0.6 else 'crown_b')
    G.round_tree(B, A, x, y, h, r, cell, 'trunk', seed=k, seg=6, rings=3, squash=0.82, trunk_r=0.45, amp=0.14)

# ---------------------------------------------------------------- windbreak hedge (north) and packing shed (south-east)
G.hedge(B, A, 'buildings', [(-66, 58), (-30, 63), (8, 61), (40, 64), (62, 58)], 7.5, 5.0, 'hedge', seed=3, step=6.0)
G.house(B, A, 56, -52, 4, 13.0, 8.5, 5.2, 9.2, ('shed_wall', 'shed_end'), 'shed_roof', porch=None, chimney=None,
        stone='stone')
for (x, y, lv, rot) in ((44.5, -59, 0, 3), (47.5, -59.5, 0, -4), (46, -59.2, 1, 10), (44.6, -55.5, 0, 6)):
    B.set_frame(x, y, rot)
    zb = lv * 2.3
    G.box(B, A, 'buildings', 0, 0, 2.8, 2.2, zb, zb + 2.2, 'crate', 'crate', faces='nsewt',
          base=(G.BASE if lv == 0 else None), under='crate', zb=(G.ZB if lv == 0 else None))
    B.set_frame()

# ---------------------------------------------------------------- the ground sheet
X, Y = G.decal_points(A, 'decal', R_DECAL)
P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
U = X * ca + Y * sa
V = -X * sa + Y * ca
wob = tk.fbm(P, 1 / 8.0, 3, 21).reshape(X.shape) - 0.5
strip = np.zeros(X.shape)
for (v, u0, u1) in ROWS:
    inrow = tk.smoothstep(2.8, 1.6, np.abs(V - v) + 0.6 * wob) * tk.smoothstep(u0 - 7, u0 - 3, U) * tk.smoothstep(u1 + 7, u1 + 3, U)
    strip = np.maximum(strip, inrow)
soil = C('#5a4630') * (0.85 + 0.3 * tk.fbm(P, 1 / 2.0, 2, 22).reshape(X.shape))[..., None]
rgb, a = soil, strip * 0.55
yard = tk.smoothstep(16.0, 8.0, np.hypot((X - 52) / 1.4, Y + 54) + 4 * wob) * 0.5
rgb, a = G.over(C('#6b6040') * np.ones(X.shape + (3,)), yard, rgb, a)
vis, ao, inside = G.sun_shadow([B.mesh('buildings')], X, Y, 2.5)
shade_a = np.clip(0.50 * (1 - vis) + 0.35 * (1 - ao), 0, 0.6)
rgb, a = G.over(np.broadcast_to(C('#1a200f'), rgb.shape), shade_a, rgb, a)
a = a * tk.smoothstep(R_DECAL - 2, R_DECAL - 10, np.hypot(X, Y) * (1 + 0.08 * wob))
A.put('decal', np.concatenate([rgb, a[..., None]], -1))
B.add_mesh('ground', G.decal_mesh(R_DECAL, 2.5, A, 'decal', rings=6, seg=44), local=False)

PARTS = [('buildings', 'opaque', {}), ('ground', 'blend', {})]
NOTES = ('Frost-Hardy Orchard: ~55 dwarf apple trees (round crowns with red fruit, young ones at some row ends) in 7 '
         'ragged rows turned 6 degrees, hedge windbreak on the north, timber packing shed + crates in the SE; blended '
         'sheet with soil strips under the rows and the trees\' shadows. Solids run down to z = -20.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, notes=NOTES)
        G.review(NAME, 'green_mars')
    else:
        G.quick(NAME, B, A, PARTS, dist=300)
