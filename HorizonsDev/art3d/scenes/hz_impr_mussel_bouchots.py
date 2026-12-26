# -*- coding: utf-8 -*-
"""Mussel Bouchots (batch WI, IMPROVEMENT_HZ_MUSSEL_BOUCHOTS) - tile improvement on a WATER plot (coast, tropical coast).

Row brief (art_WI.tsv): mussel poles on a water plot, about 0.7 plot across - four to six straight rows of thin wooden
poles sticking up out of the water, each wrapped from the waterline halfway up in dark blue-black mussel clusters; one
small flat boat; recognisable by the long parallel rows of poles; no ground plate.

What stands on the plot (the origin is the water surface): five straight rows of weathered oak poles, turned 14
degrees, rows 85-120 units long and 20 apart (the block about 125 across); every pole runs from z -20 (under the
game's half-transparent water) to 6.5 above it and carries a knobbly blue-black sleeve of mussels from below the
waterline to about 3.6; a faint line of broken water along each row (one 'blend' strip per row at z 1, alpha at most
0.35) so the rows still read at game zoom, where a pole is under a pixel wide; a flat work boat with crates of mussels
at the end of the middle row. No water sheet, no plate. Budget: about 2,600 triangles, one 256 x 256 DXT5 texture.

    python scenes\\hz_impr_mussel_bouchots.py [quick|full|stage]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_mussel_bouchots'
BATCH = 'WI'
ROT = 14.0

A = G.Atlas(256)
A.grid(['pole', 'mussel', 'hull', 'deck', 'crate', 'stone'], 0, 0, 4, 64)
A.add('foam', 0, 128, 256, 64, pad=2)
def p_pole(U, V, iw, ih):
    """Weathered oak above the water (the top quarter of the swatch: z 6.5 .. 0), dark with weed below it, so the
    part seen through the game's water does not show as a pale needle."""
    col = G.fill(U, '#8b7d66') * (0.9 + 0.2 * G.noise_img(U, V, iw, ih, 0.5, 1))[..., None]
    return G.mix_rgb(col, C('#26302a'), tk.smoothstep(0.24, 0.30, V))


A.paint('pole', p_pole)


def p_mussel(U, V, iw, ih):
    k = G.noise_img(U, V, iw, ih, 0.6, 2)
    col = G.mix_rgb(C('#161a24'), C('#2c3448'), tk.smoothstep(0.45, 0.65, k))
    shell = G.noise_img(U, V, iw, ih, 1.2, 3) > 0.62                    # the blue sheen of the shells
    col = G.lay(col, '#4a5a78', shell.astype(np.float64) * 0.7)
    return col * (0.9 + 0.2 * (1 - V))[..., None]


def p_foam(U, V, iw, ih):
    """A long line of broken water: white streaks along U, alpha fading to 0 at the sides and the ends."""
    nz = G.noise_img(U * 4, V, iw, ih, 0.25, 4)
    streak = tk.smoothstep(0.5, 0.75, G.noise_img(U * 8, V * 0.5, iw, ih, 0.4, 5))
    col = G.fill(U, '#e8eef0')
    side = tk.smoothstep(0.0, 0.35, V) * tk.smoothstep(1.0, 0.65, V)
    ends = tk.smoothstep(0.0, 0.06, U) * tk.smoothstep(1.0, 0.94, U)
    al = np.clip((0.20 + 0.40 * streak) * side * ends * (0.7 + 0.6 * nz), 0, 0.55)
    return np.concatenate([col, al[..., None]], -1)


A.paint('mussel', p_mussel)
A.paint('foam', p_foam)
A.paint('hull', G.p_flat('#3d5560', 0.08, 6))
A.paint('deck', G.p_wall_long('#8a7656', n=5, seed=7, windows=(), plinth=1.0))
A.paint('crate', G.p_wall_long('#6e5b44', n=3, seed=8, windows=(), plinth=1.0))
A.paint('stone', G.p_stone())

B = G.Builder()
ca, sa = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))


def W(u, v):
    return u * ca - v * sa, u * sa + v * ca


ROWS = [(-39, -50, 46), (-13, -58, 56), (13, -60, 50), (39, -52, 58)]     # v, u start, u end: rows 26 apart
SP = 4.2                       # poles close along the row and far between the rows: rows, not a grid
for i, (v, u0, u1) in enumerate(ROWS):
    n = int((u1 - u0) // SP) + 1
    for j in range(n):
        if G.h1(i * 37 + j * 11, 2) < 0.05:                # a pole lost to a storm now and then
            continue
        u = u0 + j * SP
        x, y = W(u, v + 0.35 * (G.h1(i * 7 + j, 3) - 0.5))
        G.post(B, A, 'buildings', x, y, 6.5 - 0.6 * G.h1(i + j * 5, 4), 0.45, 'pole', seg=4, base=-20.0, cap='pole',
               rot=ROT + 45)
        B.set_frame(x, y, 0)
        B.add_mesh('buildings', G.lumpy(1.3, 1.2, 2.8, 0.9, 4, 2, A, 'mussel', amp=0.22, seed=i * 100 + j))
        B.set_frame()
    # the line of broken water along the row
    xa, ya = W(u0 - 6, v)
    xb, yb = W(u1 + 6, v)
    L = math.hypot(xb - xa, yb - ya)
    G.flat_patch(B, A, 'foam', (xa + xb) / 2, (ya + yb) / 2, ROT, L, 6.5, 'foam', z=1.0)

# the work boat at the end of the middle row, crates of mussels on deck
bx, by = W(66, 0)
G.boat(B, A, 'buildings', bx, by, ROT + 8, 13.0, 4.8, 1.4, 'hull', 'deck')
for k, (cu, cv) in enumerate(((-2.0, -0.9), (-2.0, 1.0), (1.2, 0.0))):
    cx, cy = bx + (cu * math.cos(math.radians(ROT + 8)) - cv * math.sin(math.radians(ROT + 8))), by + (cu * math.sin(math.radians(ROT + 8)) + cv * math.cos(math.radians(ROT + 8)))
    B.set_frame(cx, cy, ROT + 8 + 5 * k)
    G.box(B, A, 'buildings', 0, 0, 2.2, 1.7, 1.4, 2.7, 'crate', 'mussel', faces='nsewt')
    B.set_frame()

PARTS = [('buildings', 'opaque', {}), ('foam', 'blend', {})]
NOTES = ('Mussel Bouchots: 5 straight rows (turned 14 degrees, 85-120 long, 20 apart) of ~62 oak poles (z -20..6.5) '
         'with knobbly blue-black mussel sleeves from below the waterline to ~3.6; a faint line of broken water per '
         'row (blend, z 1); a flat work boat with crates. No water sheet, no plate.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, terrains=('coast', 'coast_tropical'), notes=NOTES)
        G.review(NAME, 'coast', water=True)
    else:
        G.quick(NAME, B, A, PARTS, terrain='coast', dist=260, target_z=0.0)
