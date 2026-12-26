# -*- coding: utf-8 -*-
"""Shellfish Parks (batch WI, IMPROVEMENT_HZ_SHELLFISH_PARKS) - tile improvement on a WATER plot (coast, tropical coast).

Row brief (art_WI.tsv): oyster and mussel park on a water plot, about 0.8 plot across - rows of low iron trestle tables
just above the water carrying dark mesh bags, a few lines of floating buoys with ropes, and a small work boat;
recognisable by the trestle rows with bags; no ground plate.

What stands on the plot (the origin is the water surface): six rows of low trestle tables, turned -10 degrees, three
tables to a row with gaps between them (the block about 145 x 85); each table carries a layer of dark mesh oyster bags
1.2-1.9 above the water on iron trestles whose legs run on down to z -20 (seen through the game's water at half
strength); three lines of orange floats on ropes (mussel long-lines) beyond the tables; a small work boat with a white
wheelhouse. No water sheet, no plate. Budget: about 1,700 triangles, one 256 x 256 DXT1 texture.

    python scenes\\hz_impr_shellfish_parks.py [quick|full|stage]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_shellfish_parks'
BATCH = 'WI'
ROT = -10.0

A = G.Atlas(256)
A.add('bags', 0, 0, 256, 64, pad=2)
A.grid(['iron', 'buoy', 'rope', 'hull', 'deck', 'cabin', 'crate', 'leg'], 0, 64, 4, 64)


def p_bags(U, V, iw, ih):
    """A row of mesh bags along U on a table: dark rounded bags with a lighter mesh, shells showing grey-white
    through some of them, the iron frame between and round them."""
    n = 7
    k = np.modf(U * n)[0]
    bag = (np.abs(k - 0.5) < 0.43) & (np.abs(V - 0.5) < 0.40)
    col = G.fill(U, '#6f5745')                                    # the iron frame (rust)
    body = G.mix_rgb(C('#2a3a34'), C('#3c4e45'), G.noise_img(U, V, iw, ih, 0.3, 1))
    mesh = (np.modf(U * iw / 3.0)[0] < 0.25) | (np.modf(V * ih / 3.0)[0] < 0.25)
    body = np.where(mesh[..., None], body * 1.45, body)
    shells = (G.noise_img(U, V, iw, ih, 0.9, 2) > 0.60) & (G.h1(np.floor(U * n), 3) < 0.5)[..., None][..., 0]
    body = np.where(shells[..., None], C('#b9b4a8'), body)
    col = np.where(bag[..., None], body, col)
    edge = bag & ((np.abs(k - 0.5) > 0.38) | (np.abs(V - 0.5) > 0.35))
    return np.where(edge[..., None], col * 0.7, col)


A.paint('bags', p_bags)
A.paint('iron', G.p_flat('#4e3f35', 0.12, 4, 0.5))
A.paint('leg', G.p_flat('#3a302a', 0.10, 5, 0.5))
A.paint('buoy', G.p_flat('#e2672a', 0.08, 6, 0.4))
A.paint('rope', G.p_flat('#4a4238', 0.06, 7))
A.paint('hull', G.p_flat('#2f4a5a', 0.08, 8))
A.paint('deck', G.p_wall_long('#8a7656', n=5, seed=9, windows=(), plinth=1.0))
A.paint('cabin', G.p_wall_long('#e8e6e0', n=1, seed=10, windows=((0.15, 0.45), (0.55, 0.85)), plinth=1.0))
A.paint('crate', G.p_wall_long('#6e5b44', n=3, seed=11, windows=(), plinth=1.0))

B = G.Builder()
ca, sa = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))


def W(u, v):
    return u * ca - v * sa, u * sa + v * ca


Z0, Z1 = 1.2, 1.9              # the bag layer
TW = 3.6                       # table width
ROWS = [(-35, [(-66, -42), (-37, -11), (-6, 22)]), (-21, [(-60, -34), (-29, -1), (4, 30)]),
        (-7, [(-70, -44), (-39, -12), (-7, 18)]), (7, [(-62, -36), (-31, -4), (1, 28), (33, 52)]),
        (21, [(-58, -33), (-28, -2), (3, 26)]), (35, [(-50, -25), (-20, 6), (11, 36)])]
for (v, tables) in ROWS:
    for (u0, u1) in tables:
        L = u1 - u0
        cx, cy = W((u0 + u1) / 2, v)
        B.set_frame(cx, cy, ROT)
        G.box(B, A, 'buildings', 0, 0, L, TW, Z0, Z1, 'iron', None, faces='nsew')
        B.poly('buildings', np.array([[-L / 2, -TW / 2, Z1], [L / 2, -TW / 2, Z1], [L / 2, TW / 2, Z1], [-L / 2, TW / 2, Z1]]),
               G.rect_uv(A.uv('bags'), [0, L / 34.0, L / 34.0, 0], [1, 1, 0, 0]), out=(0, 0, 1))      # every table < 34: u stays in the swatch
        B.set_frame()
        for t in np.linspace(-L / 2 + 1.0, L / 2 - 1.0, 3):          # three trestles, two legs each
            for s in (-1.1, 1.1):
                x, y = W((u0 + u1) / 2 + t, v + s)
                G.post(B, A, 'buildings', x, y, Z0, 0.22, 'leg', seg=4, base=-20.0, rot=ROT + 45)

# mussel long-lines: orange floats on a rope, beyond the tables (north-east)
for k, (v, u0, u1, n) in enumerate(((52, -40, 30, 8), (62, -30, 42, 8), (-52, 0, 60, 7))):
    xa, ya = W(u0, v)
    xb, yb = W(u1, v)
    G.flat_patch(B, A, 'buildings', (xa + xb) / 2, (ya + yb) / 2, ROT, math.hypot(xb - xa, yb - ya), 0.5, 'rope', z=0.35)
    for i in range(n):
        x, y = W(u0 + (u1 - u0) * i / (n - 1), v)
        B.set_frame(x, y, 0)
        B.add_mesh('buildings', G.lumpy(1.25, 1.25, 1.1, 0.3, 6, 3, A, 'buoy', amp=0.06, seed=k * 10 + i))
        B.set_frame()

# the work boat, with bags on deck
bx, by = W(62, -10)
G.boat(B, A, 'buildings', bx, by, ROT + 75, 14.0, 5.0, 1.5, 'hull', 'deck', cabin='cabin')
for k, du in enumerate((2.5, 4.6)):
    x, y = bx + du * math.cos(math.radians(ROT + 75)), by + du * math.sin(math.radians(ROT + 75))
    B.set_frame(x, y, ROT + 75)
    G.box(B, A, 'buildings', 0, 0, 1.8, 3.2, 1.5, 2.3, 'crate', 'bags', faces='nsewt')
    B.set_frame()

PARTS = [('buildings', 'opaque', {})]
NOTES = ('Shellfish Parks: 6 rows of low trestle tables (19 tables, turned -10 degrees) with dark mesh oyster bags at '
         'z 1.2-1.9 on iron trestles whose legs run to -20; 3 lines of orange floats on ropes; a work boat with a '
         'wheelhouse. No water sheet, no plate.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, terrains=('coast', 'coast_tropical'), notes=NOTES)
        G.review(NAME, 'coast', water=True)
    else:
        G.quick(NAME, B, A, PARTS, terrain='coast', dist=260, target_z=0.0)
