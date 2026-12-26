# -*- coding: utf-8 -*-
"""Pioneer Soil Crust (batch WT, IMPROVEMENT_HZ_PIONEER_CRUST) - tile improvement on green Mars / green Moon.

Row brief (art_WT.tsv): biological soil crust on a green plot - low dark-green and black patches, scattered
yellow-orange lichen rosettes and moss cushions over the whole plot, two small seeding tents and a stack of sacks at
one corner; must read as "seeded ground", not as a farm; soft blended ground, no plot-sized plate.

What stands on the plot: almost all of it is ONE soft blended ground sheet (z 2.5): a patchy rust-brown wash of
freshly seeded soil (grey-green inoculum pellets in it), knobbly black-green crust patches over about half of it, a
few hundred small lichen rosettes (ochre, orange) and moss spots. Between the patches the terrain shows everywhere.
Neighbours (the coordinator: no grid of tiles): every pattern on the sheet repeats every 180 units (tile_noise), and
its outline is an indented square whose indentations are the same on opposite edges (edge_mask) - alone it is a
ragged, broken patch; beside more crust it continues into the neighbour's sheet (the last 5 units of both sheets
cross-fade over the shared edge) and the block reads as one seeded area with irregular holes on the plot lines.
Solid parts: seven survey stakes, two A-frame seeding tents (orange and sand) and a stack of grey-green sacks in the
south-east corner. No rows anywhere (not a farm). 3D moss cushions were tried and dropped: the sheet at z 2.5 hides
anything lower. The Sol map has no hills on Mars or the Moon (ENGINE_FACTS_R8_WORLD; C2C_Sol.py 680-715), so the
ground under a green plot is flat to +-2 units; the improvement's XML allows hills in principle.
Budget: about 700 triangles, one 512 x 512 DXT5 texture - 512 because the sheet fills the plot and must carry
rosettes of 1-2 units (2 texels per unit).

    python scenes\\hz_impr_pioneer_crust.py [quick|full|stage]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_pioneer_crust'
BATCH = 'WT'
HALF = 93.0                    # the sheet: the plot (90) plus a 3-unit overlap into each neighbour (cross-fade)

A = G.Atlas(512)
A.add('decal', 0, 0, 384, 384, pad=4)
A.grid(['canvas_orange', 'canvas_sand', 'end_orange', 'end_sand', 'sack', 'stake'], 384, 0, 2, 64)
A.paint('canvas_orange', G.p_canvas('#d8692b', 1))
A.paint('canvas_sand', G.p_canvas('#cdbb88', 2))
A.paint('end_orange', G.p_canvas('#c75f27', 3, seams=1))
A.paint('end_sand', G.p_canvas('#bcab7c', 4, seams=1))
A.paint('sack', G.p_canvas('#7f8b69', 5, seams=2))
A.paint('stake', G.p_flat('#c9b48a', 0.05, 7))
x0, y0, w0, h0, pd = A.rects['stake']
A.img[y0:y0 + 14, x0:x0 + w0, :3] = C('#e0471f')                       # the stakes' painted tips

B = G.Builder()
rng = np.random.default_rng(5)
MASK_SEED = 121             # edge profiles: corners filled, bays off-centre (x +41 on N/S, y -40 on E/W): no 'rug' X shape

# ---------------------------------------------------------------- solids
TENTS = [(55, -56, 18, 10.0, 7.0, 6.2, 'canvas_orange', 'end_orange'), (68, -42, -8, 8.5, 6.0, 5.4, 'canvas_sand', 'end_sand')]
for (x, y, rot, w, d, h, c, e) in TENTS:
    G.tent(B, A, 'buildings', x, y, rot, w, d, h, c, e)
SACKS = [(51, -67, 0, 0), (54.2, -67, 0, 0), (57.4, -67.2, 0, 0), (52.6, -66.9, 1, 8), (55.8, -67.1, 1, -6), (54.2, -67, 2, 3)]
for (x, y, lvl, rr) in SACKS:
    B.set_frame(x, y, 20 + rr)
    zb = 0.0 + lvl * 1.15
    G.box(B, A, 'buildings', 0, 0, 3.0, 2.0, zb, zb + 1.2, 'sack', 'sack', faces='nsewt', base=(G.BASE if lvl == 0 else None),
          under='sack', zb=(G.ZB if lvl == 0 else None))
    B.set_frame()
stakes = []
while len(stakes) < 7:
    q = rng.uniform(-70, 70, 2)
    if np.hypot(*q) < 60 and np.hypot(q[0] - 60, q[1] + 52) > 20 and all(np.hypot(*(q - p)) > 22 for p in stakes):
        stakes.append(q)
for q in stakes:
    G.post(B, A, 'buildings', q[0], q[1], 5.0, 0.28, 'stake', seg=4, cap='stake')

# ---------------------------------------------------------------- the ground sheet
X, Y = G.decal_points(A, 'decal', HALF)
P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
M = G.edge_mask(X, Y, MASK_SEED, depth=22.0, cut=5.0, soft=14.0)
big = G.tile_noise(X, Y, 1 / 38.0, 2, 41)
D = M * np.clip(0.80 + 1.0 * (big - 0.5), 0.3, 1)                      # density: large-scale, tileable
D = D * tk.smoothstep(0.30, 0.42, G.tile_noise(X, Y, 1 / 26.0, 2, 47))    # a few interior clearings (tileable)
# 1. the seeded soil: a patchy rust-brown wash, speckled with grey-green inoculum pellets
soil = C('#7a4c2c') * (0.85 + 0.3 * tk.fbm(P, 1 / 3.0, 2, 22).reshape(X.shape))[..., None]
pel = tk.fbm(P, 1 / 0.9, 2, 23).reshape(X.shape) > 0.66
soil = np.where(pel[..., None], C('#8e9a78'), soil)
sw = G.tile_noise(X, Y, 1 / 10.0, 3, 24)
soil_a = 0.55 * tk.smoothstep(0.20, 0.55, D * (0.6 + 0.8 * sw))
# 2. crust patches: knobbly black-green, where the density is high
cn = G.tile_noise(X, Y, 1 / 13.0, 4, 25)
crust_a = tk.smoothstep(0.43, 0.49, cn) * tk.smoothstep(0.25, 0.70, D) * 0.92
knob = tk.fbm(P, 1 / 1.1, 2, 26).reshape(X.shape)
crust = G.mix_rgb(C('#161a10'), C('#3d4828'), tk.fbm(P, 1 / 6.0, 2, 27).reshape(X.shape)) * (0.7 + 0.6 * knob)[..., None]
rgb, a = G.over(crust, crust_a, soil, soil_a)


# 3. moss spots and lichen rosettes: small irregular blotches (not flowers), muted, more of them on the crust
def spots(n, rmin, rmax, colours, seed, on_crust=0.7):
    r2 = np.random.default_rng(seed)
    col = np.zeros(X.shape + (3,))
    al = np.zeros(X.shape)
    placed = tries = 0
    while placed < n and tries < n * 60:
        tries += 1
        q = r2.uniform(-88, 88, 2)
        ix = min(int((q[0] + HALF) / (2 * HALF) * X.shape[1]), X.shape[1] - 1)
        iy = min(int((HALF - q[1]) / (2 * HALF) * X.shape[0]), X.shape[0] - 1)
        if r2.random() > D[iy, ix]:
            continue
        if crust_a[iy, ix] < 0.3 and r2.random() < on_crust:
            continue
        rad = r2.uniform(rmin, rmax)
        c = C(colours[r2.integers(len(colours))])
        dd = np.hypot(X - q[0], Y - q[1])
        near = dd < rad * 1.6
        if not near.any():
            continue
        edge = rad * (0.75 + 0.5 * tk.fbm(np.stack([X[near], Y[near], np.full(near.sum(), seed * 3.0)], 1), 1 / 0.7, 2, seed + placed))
        m = np.zeros(X.shape)
        m[near] = tk.smoothstep(edge, edge - 0.3, dd[near])
        cc = c * (0.85 + 0.25 * knob)[..., None]
        col = np.where((m > al)[..., None], cc, col)
        al = np.maximum(al, m)
        placed += 1
    return col, al


moss_c, moss_a = spots(170, 0.6, 1.3, ['#4f8a2c', '#3f7a26', '#68a03a'], 31, on_crust=0.5)
rgb, a = G.over(moss_c, moss_a * 0.95, rgb, a)
lich_c, lich_a = spots(260, 0.45, 1.1, ['#c9a43a', '#c06c2e', '#d3b84c', '#a9ae68', '#b5582b'], 32, on_crust=0.8)
rgb, a = G.over(lich_c, lich_a, rgb, a)
# 4. contact shading round the solids
vis, ao, inside = G.sun_shadow([B.mesh('buildings')], X, Y, 2.5)
shade_a = np.clip(0.45 * (1 - vis) + 0.35 * (1 - ao), 0, 0.55)
rgb, a = G.over(np.broadcast_to(C('#1a1c10'), rgb.shape), shade_a, rgb, a)
a = a * tk.smoothstep(HALF, HALF - 5.0, np.maximum(np.abs(X), np.abs(Y)))       # the 5-unit cross-fade at the rim
A.put('decal', np.concatenate([rgb, a[..., None]], -1))
B.add_mesh('ground', G.square_decal_mesh(HALF, 2.5, A, 'decal', n=16), local=False)

PARTS = [('buildings', 'opaque', {}), ('ground', 'blend', {})]
NOTES = ('Pioneer Soil Crust: one plot-filling blended ground sheet (patchy seeded rust-brown soil, black-green crust '
         'patches, lichen rosettes, moss spots), tileable every 180 units, indented outline (edge_mask) - alone a ragged '
         'patch, beside more crust one continuous area; 7 survey stakes, 2 seeding tents + sacks in the SE corner. '
         'Solids run down to z = -20.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, notes=NOTES)
        G.review(NAME, 'green_mars')
    else:
        G.quick(NAME, B, A, PARTS, dist=330)
