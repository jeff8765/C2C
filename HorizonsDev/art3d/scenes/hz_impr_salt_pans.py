# -*- coding: utf-8 -*-
"""Salt Pans (batch WI, IMPROVEMENT_HZ_SALT_PANS) - tile improvement on a WATER plot (TERRAIN_COAST_TROPICAL).

Row brief (art_WI.tsv): salt pans on a water plot, about 0.8 plot across - a grid of six to nine shallow basins with
low brown clay banks, the water in them shading from sea blue to pale pink to white crust, one or two cone-shaped heaps
of white salt on the banks; must read as flat basins, not as a building; no plot-sized ground plate.

Version 2 (rework after the game frames of 2026-11-15, bench r8p3: version 1 showed large, hard-edged, saturated
rectangles lying on the open sea like boards, and collided with rock features). Now: seven smaller basins of irregular
shape (no two alike, corners pushed out of square) laid along a gentle curve like pans on a tidal flat, the cluster
about 105 x 70 units (0.6 plot); brine only 0.45 above the sea, clay banks 0.95, sloping briefly into the water; muted
colours close to the game's sea palette (grey-blue reservoir, sage, dusty pink, off-white crust); and a soft wet-sand
flat round and between the basins (blended, writing depth, z 0.3, ragged alpha that fades to 0 into the sea), so the
works sit in shallows instead of floating, and no straight outer edge exists. Two small salt cones. No water sheet.
Budget: about 700 triangles, one 256 x 256 DXT5 texture.

    python scenes\\hz_impr_salt_pans.py [quick|full|stage]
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

NAME = 'hz_impr_salt_pans'
BATCH = 'WI'
Z_BRINE, Z_BANK, Z_FOOT, Z_FLAT = 0.45, 0.95, -3.0, 0.3
R_FLAT = 66.0

A = G.Atlas(256)
STAGES = ['brine_1', 'brine_2', 'brine_3', 'brine_4', 'brine_5', 'crust_1', 'crust_2']
A.grid(STAGES + ['bank_top'], 0, 0, 4, 64)
A.grid(['bank_side', 'salt'], 0, 128, 2, 64)
A.add('flat', 128, 128, 128, 128, pad=4)
BRINE = {'brine_1': '#3f6878', 'brine_2': '#557f86', 'brine_3': '#86a196', 'brine_4': '#ad9098', 'brine_5': '#b9a0a4',
         'crust_1': '#d6d0c8', 'crust_2': '#e0dbd3'}


def p_brine(colour, seed, crust=False):
    def f(U, V, iw, ih):
        nz = G.noise_img(U, V, iw, ih, 0.08, seed)
        col = G.fill(U, colour) * (0.93 + 0.12 * nz)[..., None]
        if crust:
            cr = G.noise_img(U, V, iw, ih, 0.35, seed + 1)
            col = G.lay(col, '#ebe8e2', (cr > 0.58).astype(np.float64) * 0.6)
        return col
    return f


for i, s in enumerate(STAGES):
    A.paint(s, p_brine(BRINE[s], 10 + i, crust=s.startswith('crust')))
A.paint('bank_top', G.p_flat('#86704f', 0.12, 21, 0.4))
A.paint('bank_side', G.p_flat('#5e4d3a', 0.12, 22, 0.4))
A.paint('salt', G.p_flat('#eceae4', 0.05, 23, 0.3))

B = G.Builder()
rng = np.random.default_rng(11)

# ---------------------------------------------------------------- basins along a gentle curve (centre, length, depth, turn)
BASINS = [(-40, 14, 22, 16, 18, 'brine_1'), (-17, 22, 20, 15, 8, 'brine_2'), (6, 24, 21, 14, -4, 'brine_3'),
          (29, 18, 19, 15, -16, 'brine_4'), (-28, -6, 18, 14, 14, 'brine_5'), (-5, 2, 19, 13, 2, 'crust_1'),
          (17, -2, 18, 14, -10, 'crust_2')]
centres = []
for bi, (cx, cy, L, D, rot, stage) in enumerate(BASINS):
    a = math.radians(rot)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    loc = np.array([[-L / 2, -D / 2], [L / 2, -D / 2], [L / 2, D / 2], [-L / 2, D / 2]])
    loc = loc + rng.uniform(-2.2, 2.2, loc.shape)                       # no two alike, nothing square
    c = [np.array([cx, cy]) + R @ p for p in loc]
    cen = np.mean(c, 0)
    centres.append((cen, max(L, D) / 2))
    ce = [p + (p - cen) / np.linalg.norm(p - cen) * 0.8 for p in c]       # the brine reaches under the banks
    B.poly('buildings', np.array([np.r_[p, Z_BRINE] for p in ce]), G.quad_uv(A.uv(stage)), out=(0, 0, 1), local=False)
    for side in range(4):
        p, q = c[side], c[(side + 1) % 4]
        t = (q - p) / np.linalg.norm(q - p)
        out = np.array([t[1], -t[0]])
        if out @ ((p + q) / 2 - cen) < 0:
            out = -out
        pts = [p - t * 1.2, (2 * p + q) / 3 + out * rng.uniform(-0.4, 0.4), (p + 2 * q) / 3 + out * rng.uniform(-0.4, 0.4), q + t * 1.2]
        for a0, a1 in zip(pts[:-1], pts[1:]):
            o0, o1 = a0 + out * 1.2, a1 + out * 1.2
            f0, f1 = a0 + out * 4.5, a1 + out * 4.5
            B.poly('buildings', np.array([np.r_[a0, Z_BANK], np.r_[a1, Z_BANK], np.r_[o1, Z_BANK], np.r_[o0, Z_BANK]]),
                   G.quad_uv(A.uv('bank_top')), out=(0, 0, 1), local=False)
            B.poly('buildings', np.array([np.r_[a0, Z_BRINE - 0.15], np.r_[a1, Z_BRINE - 0.15], np.r_[a1, Z_BANK], np.r_[a0, Z_BANK]]),
                   G.quad_uv(A.uv('bank_side')), out=np.r_[-out, 0], local=False)
            B.poly('buildings', np.array([np.r_[o0, Z_BANK], np.r_[o1, Z_BANK], np.r_[f1, Z_FOOT], np.r_[f0, Z_FOOT]]),
                   G.quad_uv(A.uv('bank_side')), out=np.r_[out, 0.8], local=False)
# two small salt cones on the crystallisers' banks
for (x, y, r, h) in ((-4, -6.5, 2.4, 3.0), (27, -6, 2.0, 2.6)):
    B.set_frame(x, y, 0)
    cone = mk.cylinder(r, h, seg=8, r_top=0.0, caps=False, z0=Z_BANK - 0.2, smooth=True)
    u0, v0, u1, v1 = A.uv('salt')
    cone.uv = np.stack([u0 + (u1 - u0) * (0.5 + cone.v[:, 0] / (2 * r)), v0 + (v1 - v0) * (0.5 - cone.v[:, 1] / (2 * r))], 1)
    B.add_mesh('buildings', cone)
    B.set_frame()

# ---------------------------------------------------------------- the wet-sand flat (blended, ragged, fading into the sea)
X, Y = G.decal_points(A, 'flat', R_FLAT)
P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
wob = tk.fbm(P, 1 / 7.0, 3, 31).reshape(X.shape) - 0.5
d = np.full(X.shape, np.inf)
for cen, rr in centres:
    d = np.minimum(d, np.hypot(X - cen[0], Y - cen[1]) - rr)
sand = G.mix_rgb(C('#7e735c'), C('#9a8f74'), tk.fbm(P, 1 / 3.0, 2, 32).reshape(X.shape))
a = tk.smoothstep(14.0, 2.0, d + 9.0 * wob) * 0.62
a = a * tk.smoothstep(R_FLAT - 1, R_FLAT - 8, np.hypot(X, Y))
A.put('flat', np.concatenate([sand, a[..., None]], -1))
B.add_mesh('flat', G.decal_mesh(R_FLAT, Z_FLAT, A, 'flat', rings=5, seg=40), local=False)

PARTS = [('buildings', 'opaque', {}), ('flat', 'blend_zw', {})]
NOTES = ('Salt Pans v2 (after the game frames): 7 small irregular basins on a curve (brine z 0.45, muted blue -> sage '
         '-> dusty pink -> off-white), low crooked clay banks (0.95) sloping to -3, a soft wet-sand flat (blend_zw, '
         'z 0.3) fading into the sea, 2 salt cones; cluster ~105 x 70. No water sheet, no straight outer edge.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, terrains=('coast_tropical', 'coast'), notes=NOTES)
        G.review(NAME, 'coast_tropical', water=True)
    else:
        G.quick(NAME, B, A, PARTS, terrain='coast_tropical', dist=260, target_z=0.0)
