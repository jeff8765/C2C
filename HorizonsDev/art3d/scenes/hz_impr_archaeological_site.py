# -*- coding: ascii -*-
"""Round 10 "Strata", plan section 7 E1 - Archaeological Site (live IMPROVEMENT_ARCHEOLOGICAL_SITE, art only), home CN.
Replaces the plot-filling ForestPreserve.nif stand-in, which cannot share a tile.

A small open excavation: a stepped trench (painted on the ground sheet - nothing can be cut below the game's terrain:
two steps down, risers lit or shaded by the way they face the sun, a dark floor with a string grid and the stones of
an old wall footing showing), corner stakes, a spoil heap to the east, a sieve on legs, buckets and a stack of finds
trays, and a cream canvas awning on four poles over the west half. Footprint 30 x 26, awning 10 high.
Solids run on down to z = -20; the spoil heap is a lumpy mound sunk into the ground (no plate); everything that must
be seen rises above the ground sheet at z 2.5.

    python scenes\\hz_impr_archaeological_site.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r10e_common as E  # noqa: E402
from _r10e_common import G, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img  # noqa: E402

NAME = 'hz_impr_archaeological_site'
HOME = 'CN'
PIT = (-2.0, -0.5, 16.0, 12.0)          # centre x, y, width, depth

A = G.Atlas(256)
A.add('decal', 0, 0, 160, 160, pad=4)
A.grid(['canvas', 'canvas_under', 'pole', 'spoil', 'sieve', 'wood', 'bucket', 'tray', 'stake', 'dark'], 160, 0, 3, 32)


def p_sieve(U, V, iw, ih):
    col = fill(U, '#6b5236')
    mesh = (np.abs(np.modf(U * 9)[0] - 0.5) > 0.38) | (np.abs(np.modf(V * 6)[0] - 0.5) > 0.38)
    inner = (U > 0.1) & (U < 0.9) & (V > 0.12) & (V < 0.88)
    col = np.where((inner & ~mesh)[..., None], C('#8f7a5c') * (0.8 + 0.3 * noise_img(U, V, iw, ih, 0.4, 4))[..., None], col)
    return lay(col, '#b0a48e', (inner & mesh) * 0.9)


def p_canvas(U, V, iw, ih):
    col = fill(U, '#ece3c9') * (0.94 + 0.08 * noise_img(U, V, iw, ih, 0.3, 2))[..., None]
    return col * (1 - 0.10 * (np.modf(U * 4)[0] < 0.04))[..., None]


A.paint('canvas', G.p_canvas('#b7a77c', 2, seams=3))
A.paint('canvas_under', G.p_flat('#a89c80', 0.05, 3))
A.paint('pole', G.p_flat('#5d4a36', 0.08, 4))
A.paint('spoil', G.p_flat('#9a7d58', 0.2, 5, scale=0.5))
A.paint('sieve', p_sieve)
A.paint('wood', G.p_flat('#86684a', 0.1, 6))
A.paint('bucket', G.p_flat('#c8532e', 0.05, 7))
A.paint('tray', G.p_flat('#d4cfc0', 0.05, 8))
A.paint('stake', G.p_flat('#e8e2cf', 0.05, 9))
A.paint('dark', G.p_flat('#2e2a24', 0.05, 10))

B = G.Builder()
S = 'solid'
cx, cy, w, d = PIT
# corner stakes of the trench
for sx in (-1, 1):
    for sy in (-1, 1):
        G.post(B, A, S, cx + sx * (w / 2 + 0.6), cy + sy * (d / 2 + 0.6), 4.2, 0.28, 'stake', seg=4, cap='stake')
# the spoil heap east of the trench: a lumpy mound, its underside far below the ground
B.set_frame(11.5, 4.0, 0)
B.add_mesh(S, G.lumpy(6.5, 5.4, 10.5, -3.5, 9, 5, A, 'spoil', amp=0.16, seed=4))
B.set_frame()
# the sieve: a mesh tray on a frame, tilted toward the trench, on two legs
E.fbox(B, A, S, 11.0, -6.0, 5.0, 10, 6.0, 3.6, 0.5, 'sieve', top='sieve', pitch=-22)
for lx in (-2.6, 2.6):
    E.bar(B, A, S, (11.0 + lx, -7.6, -6.0), (11.0 + lx * 0.95, -5.6, 6.0), 0.25, 'wood')
E.bar(B, A, S, (11.0, -3.6, -6.0), (11.0, -5.0, 4.6), 0.25, 'wood')
# buckets and a stack of finds trays
E.cyl(B, A, S, 6.6, -9.0, 0.9, -1.5, 3.9, 'bucket', seg=7, cap='dark')
E.cyl(B, A, S, 8.1, -10.0, 0.9, -1.5, 3.9, 'bucket', seg=7, cap='dark')
for k in range(3):
    E.fbox(B, A, S, -12.4, -9.4, 2.9 + 0.75 * k, 8 * k - 6, 3.4, 2.4, 0.7, 'tray', faces='nsewt')
# the awning over the west half of the trench: a ridged canvas shade on four poles, khaki, seen from both sides
AX0, AX1, AY0, AY1, ZE, ZR = -10.0, -1.5, -5.0, 4.0, 8.0, 10.0
ym = (AY0 + AY1) / 2
for x, y in ((AX0, AY0), (AX1, AY0), (AX0, AY1), (AX1, AY1)):
    G.post(B, A, S, x, y, ZE, 0.3, 'pole', seg=4)
for x in (AX0, AX1):
    G.post(B, A, S, x, ym, ZR, 0.3, 'pole', seg=4)
for y0, sgn in ((AY0, -1), (AY1, 1)):
    sl = np.array([[AX0 - 0.7, y0 + sgn * 0.7, ZE - 0.3], [AX1 + 0.7, y0 + sgn * 0.7, ZE - 0.3],
                   [AX1 + 0.7, ym, ZR + 0.2], [AX0 - 0.7, ym, ZR + 0.2]])
    B.poly(S, sl, G.quad_uv(A.uv('canvas')), out=(0, sgn, 1.5), local=False)
    B.poly(S, sl - [0, 0, 0.12], G.quad_uv(A.uv('canvas_under')), out=(0, -sgn, -1.5), local=False)

def footings(X, Y, flo):
    """the stones of an old wall footing crossing the floor (an L), pale grey, and a few potsherd dots"""
    wall = (np.abs(Y - (cy + 1.0)) < 0.9) & (X > cx - 4) & (X < cx + 5) | (np.abs(X - (cx + 4.2)) < 0.9) & (Y > cy - 3) & (Y < cy + 1.9)
    P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    st = tk.fbm(P, 1 / 0.7, 2, 13).reshape(X.shape)
    rgb = np.broadcast_to(C('#a9a291'), X.shape + (3,)) * (0.75 + 0.45 * st)[..., None]
    m = (wall & flo & (st > 0.35)).astype(float)
    return rgb, m


E.contact_decal(B, A, 'decal', 18.0, solids=(S,), seed=7, rim=0.92,
                ground=E.dig_pit(cx, cy, w, d, steps=2, step_w=1.5, floor_fn=footings, seed=11, margin=5.0))

SPEC = [(S, 'opaque', {}), ('decal', 'blend', {})]
NOTES = ('E1 Archaeological Site: painted stepped trench 16 x 12 (two steps, string grid, wall footing), 4 stakes, '
         'spoil mound 11 x 9 (top 5.7), sieve on legs, 2 buckets, finds trays, ridged khaki canvas shade 9.9 x 10.4, eaves 7.7, ridge 10.2, '
         'over the west half; soft ground sheet r 18 at z 2.5.')

if __name__ == '__main__':
    E.main(NAME, B, A, SPEC, HOME, NOTES)
