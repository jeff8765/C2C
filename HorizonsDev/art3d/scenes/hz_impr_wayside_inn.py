# -*- coding: ascii -*-
"""Round 10 "Strata", plan section 7 E4 - Wayside Inn (IMPROVEMENT_HZ_WAYSIDE_INN, batch GL), home NW.

A coaching inn by the road: a two-storey half-timbered house (white render, dark oak frame, two rows of windows, a
door, a red tile roof and a chimney) with its long side to the camera, a lower timber stable wing at its east end, a
stone yard wall at the front with a gateway, the inn's sign hanging from an iron arm on a post at the roadside, and a
tree at the west gable; a trodden yard as a soft ground sheet. Footprint 28 x 24, chimney top 24.
Every wall and post runs on down to z = -20.

    python scenes\\hz_impr_wayside_inn.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r10e_common as E  # noqa: E402
from _r10e_common import G  # noqa: E402
from _r8_gfx_improvements_common import C, box_mask, lay, fill, noise_img  # noqa: E402

NAME = 'hz_impr_wayside_inn'
HOME = 'NW'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['inn_wall', 'inn_end', 'roof', 'stable_wall', 'stable_end', 'stable_roof', 'stone', 'stone_dark',
        'fascia', 'post', 'sign', 'iron', 'crown', 'trunk', 'wallcap', 'spare'], 128, 0, 4, 32)


def p_inn_wall(U, V, iw, ih):
    """long wall, v 0 = eave, 1 = ground: white render, oak frame (posts, a mid rail, braces), two window rows,
    a door in the middle of the ground floor, a stone plinth"""
    col = fill(U, '#ece6d6') * (0.95 + 0.08 * noise_img(U, V, iw, ih, 0.3, 3))[..., None]
    oak = '#4a3626'
    frame = (np.modf(U * 6)[0] < 0.05) | (np.abs(V - 0.47) < 0.025) | (V < 0.04)
    br = np.modf(U * 6)[0]
    brace = (np.abs(br - (V - 0.5) * 0.45 / 0.5 * 2) < 0.04) & (V > 0.5) & (V < 0.85) & (br < 0.45)
    col = lay(col, oak, (frame | brace).astype(float))
    for k in range(6):
        u0 = k / 6.0 + 0.30 / 6
        u1 = u0 + 0.40 / 6
        for v0, v1 in ((0.12, 0.36), (0.58, 0.80)):
            if k in (2, 3) and v0 > 0.5:
                continue
            col = lay(col, '#2b3138', box_mask(U, V, u0, u1, v0, v1))
            col = lay(col, '#efe9d8', box_mask(U, V, (u0 + u1) / 2 - 0.005, (u0 + u1) / 2 + 0.005, v0, v1))
    col = lay(col, '#3b2a1c', box_mask(U, V, 0.44, 0.56, 0.58, 0.95))
    col = lay(col, '#6d4a2c', box_mask(U, V, 0.455, 0.545, 0.61, 0.95))
    return lay(col, '#8d8573', V > 0.92)


def p_inn_end(U, V, iw, ih):
    col = fill(U, '#ece6d6') * (0.95 + 0.08 * noise_img(U, V, iw, ih, 0.3, 4))[..., None]
    oak = '#4a3626'
    col = lay(col, oak, ((np.abs(V - 0.42) < 0.02) | (np.abs(V - 0.70) < 0.02) | (U < 0.04) | (U > 0.96)).astype(float))
    col = lay(col, oak, (np.abs(U - 0.5) < 0.02) & (V < 0.42))
    for u0 in (0.22, 0.62):
        col = lay(col, '#2b3138', box_mask(U, V, u0, u0 + 0.16, 0.50, 0.64))
        col = lay(col, '#2b3138', box_mask(U, V, u0, u0 + 0.16, 0.76, 0.88))
    col = lay(col, '#2b3138', box_mask(U, V, 0.42, 0.58, 0.24, 0.36))
    return lay(col, '#8d8573', V > 0.94)


def p_sign(U, V, iw, ih):
    """the inn sign: a dark green board with a gold rim and a gold emblem (a sheaf), no letters"""
    col = fill(U, '#1f4a33')
    rim = (U < 0.08) | (U > 0.92) | (V < 0.1) | (V > 0.9)
    col = lay(col, '#d1a64a', rim.astype(float))
    em = (np.hypot((U - 0.5) / 0.22, (V - 0.42) / 0.28) < 1) | ((np.abs(U - 0.5) < 0.05) & (V > 0.4) & (V < 0.8))
    return lay(col, '#e2b955', em.astype(float))


A.paint('inn_wall', p_inn_wall)
A.paint('inn_end', p_inn_end)
A.paint('roof', G.p_roof('#9c4630', 3, n=9))
A.paint('stable_wall', G.p_corrugated('#7a5a3a', 4, ribs=18, door=(0.30, 0.62, 0.30)))
A.paint('stable_end', G.p_wall_end('#7a5a3a', seed=5, eave_v=0.45, window=False))
A.paint('stable_roof', G.p_roof('#5a5550', 6, n=7))
A.paint('stone', G.p_stone('#9b9282', '#6c6558', rows=3, cols=6))
A.paint('stone_dark', G.p_flat('#3b3833', 0.05, 7))
A.paint('fascia', G.p_flat('#4a3626', 0.05, 8))
A.paint('post', G.p_flat('#4a3626', 0.08, 9))
A.paint('sign', p_sign)
A.paint('iron', G.p_flat('#26272a', 0.05, 10))
A.paint('crown', G.p_foliage('#3d6a2a', 11, light=0.3))
A.paint('trunk', G.p_flat('#4d3b2b', 0.08, 12))
A.paint('wallcap', G.p_flat('#7f776a', 0.08, 13))
A.paint('spare', G.p_flat('#808080', 0.0, 14))

B = G.Builder()
S = 'solid'
# the inn: long side to the camera
G.house(B, A, -2.0, 4.5, 0, 17.0, 9.6, 12.4, 19.5, ('inn_wall', 'inn_end'), 'roof', porch=None, chimney=0.22, o=1.0,
        part=S, stone='stone')
# a second chimney stack at the east end so the roofline reads at a distance
B.set_frame(-2.0, 4.5, 0)
G.box(B, A, S, 6.3, 1.6, 1.9, 1.9, 15.0, 22.0, 'stone', 'stone_dark', faces='nsewt')
B.set_frame()
# the stable wing at the east end, lower, ridge north-south
G.house(B, A, 10.2, 1.0, 90, 11.0, 7.0, 6.2, 10.4, ('stable_wall', 'stable_end'), 'stable_roof', porch=None, chimney=None,
        o=0.8, part=S, stone='stone')
# the yard wall along the front with a gateway (two piers and a lintel)
WALL_Z = 3.9
for p0, p1 in (((-12.5, -7.5), (-5.5, -7.5)), ((-1.0, -7.5), (6.5, -7.5))):
    B.set_frame()
    p0, p1 = np.array(p0), np.array(p1)
    G.wall(B, A, S, p0, p1, G.ZB, WALL_Z, 'stone', (0, -1, 0))
    G.wall(B, A, S, p1, p0, G.ZB, WALL_Z, 'stone', (0, 1, 0))
    G.box(B, A, S, (p0[0] + p1[0]) / 2, p0[1], abs(p1[0] - p0[0]) + 0.3, 1.3, WALL_Z, WALL_Z + 0.5, 'wallcap', 'wallcap',
          faces='nsewt')
    for q in (p0, p1):
        G.box(B, A, S, q[0], q[1], 0.9, 1.0, G.ZB, WALL_Z, 'stone', None, faces='ew')
for x in (-5.5, -1.0):
    G.box(B, A, S, x, -7.5, 1.5, 1.5, G.ZB, 7.0, 'stone', 'stone_dark', faces='nsewt', base=G.BASE, under='stone')
G.box(B, A, S, -3.25, -7.5, 6.0, 1.2, 7.0, 7.9, 'wallcap', 'wallcap', faces='nsewtb'.replace('b', ''))
# the sign: a post at the roadside (front left), an iron arm, the board hanging facing the camera
SX, SY = -11.0, -10.5
G.post(B, A, S, SX, SY, 13.0, 0.42, 'post', seg=4, cap='post')
E.bar(B, A, S, (SX, SY, 12.3), (SX + 4.8, SY, 12.3), 0.18, 'iron')
E.bar(B, A, S, (SX, SY, 10.4), (SX + 2.2, SY, 12.2), 0.12, 'iron')
for dx in (1.6, 4.0):
    E.bar(B, A, S, (SX + dx, SY, 12.2), (SX + dx, SY, 11.0), 0.06, 'iron', seg=3)
E.fbox(B, A, S, SX + 2.8, SY, 9.4, 0, 3.8, 0.35, 3.2, 'sign', top='post', faces='nsewtb')
# a tree at the west gable
G.round_tree(B, A, -13.0, 7.5, 15.5, 4.2, 'crown', 'trunk', part=S, seed=4, seg=8, rings=4, squash=0.85, amp=0.2)


def yard(X, Y):
    rgb, a = E.earth_patch('#7b6a50', '#93826a', seed=31, amount=0.65, radius=14.0, sx=1.0, sy=0.85)(X, Y)
    road = np.abs(Y + 11.5 + 0.8 * np.sin(X / 6.0)) < 2.2
    a = np.maximum(a, 0.45 * road * E.tk.smoothstep(15.0, 9.0, np.abs(X)))
    return rgb, a


E.contact_decal(B, A, 'decal', 16.0, solids=(S,), ground=yard, seed=9, rim=0.85)

SPEC = [(S, 'opaque', {}), ('decal', 'blend', {})]
NOTES = ('E4 Wayside Inn: two-storey half-timbered inn 17 x 9.6 (eave 12.4, ridge 19.5, chimneys to 22) with red tile '
         'roof, timber stable wing 11 x 7 to 10.4, stone yard wall with a gateway, hanging sign on an iron arm (no '
         'letters), tree; soft yard + road sheet r 16 at z 2.5.')

if __name__ == '__main__':
    E.main(NAME, B, A, SPEC, HOME, NOTES)
