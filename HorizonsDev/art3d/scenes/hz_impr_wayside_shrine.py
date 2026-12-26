# -*- coding: ascii -*-
"""Round 10 "Strata", plan section 7 E3 - Wayside Shrine (IMPROVEMENT_HZ_WAYSIDE_SHRINE, batch GL), home CN.

A small roofed roadside shrine of whitewashed stone (the kind found along old roads from the Mediterranean to the
Alps and in Asia): a gabled cella about 8 x 7 with a red tile roof, its gable end with a dark arched niche facing
the camera, an offering step of rough stone before it, a tall stone marker post with a cap at the front left and a
slim cypress behind; trampled earth and a contact shadow as one small soft blended sheet. Footprint 18 x 18, 22 high.
Every wall and post runs on down to z = -20; the step's sides slope outward into the ground (no plate).

    python scenes\\hz_impr_wayside_shrine.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r10e_common as E  # noqa: E402
from _r10e_common import G  # noqa: E402
from _r8_gfx_improvements_common import C, box_mask, lay, fill, noise_img  # noqa: E402

NAME = 'hz_impr_wayside_shrine'
HOME = 'CN'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['wall', 'gable', 'roof', 'stone', 'stone_dark', 'fascia', 'step', 'soil',
        'post', 'cap', 'crown', 'trunk', 'stone_under', 'lamp', 'cloth', 'spare'], 128, 0, 4, 32)


def p_gable(U, V, iw, ih):
    """Gable end (v 0 = apex, 1 = ground): whitewash, an arched dark niche from the ground to half height with a
    warm lamp-lit figure inside, a carved band under the gable."""
    col = fill(U, '#ddd6c4') * (0.92 + 0.12 * noise_img(U, V, iw, ih, 0.3, 3))[..., None]
    col = lay(col, '#b9ae95', np.abs(V - 0.40) < 0.025)
    dx = (U - 0.5) / 0.20
    arch = ((np.abs(dx) < 1) & (V > 0.62)) | (np.hypot(dx, (V - 0.62) / 0.20) < 1)
    frame = ((np.abs(dx) < 1.35) & (V > 0.58)) | (np.hypot(dx / 1.35, (V - 0.62) / 0.26) < 1)
    col = lay(col, '#a99c80', frame.astype(float))
    col = lay(col, '#211a14', arch.astype(float))
    fig = (np.hypot((U - 0.5) / 0.06, (V - 0.70) / 0.06) < 1) | ((np.abs(U - 0.5) < 0.07) & (V > 0.74) & (V < 0.93))
    col = lay(col, '#e0b65a', fig.astype(float))
    return lay(col, '#8d8573', V > 0.94)


A.paint('wall', G.p_wall_long('#ddd6c4', n=6, seed=2, windows=(), plinth=0.86))
A.paint('gable', p_gable)
A.paint('roof', G.p_roof('#a4492c', 4, n=6))
A.paint('stone', G.p_stone('#b8ae99', '#857c6b', rows=4, cols=3))
A.paint('stone_dark', G.p_flat('#4a4238', 0.05, 5))
A.paint('fascia', G.p_flat('#7a3a24', 0.05, 6))
A.paint('step', G.p_stone('#a49a86', '#6f675a', rows=2, cols=4, seed=7))
A.paint('soil', G.p_flat('#6a5a43', 0.12, 8))
A.paint('post', G.p_stone('#cfc6b1', '#958b77', rows=8, cols=1, seed=9))
A.paint('cap', G.p_flat('#a4492c', 0.08, 10))
A.paint('crown', G.p_foliage('#2f4f26', 11, light=0.25))
A.paint('trunk', G.p_flat('#4d3b2b', 0.08, 12))
A.paint('stone_under', G.p_flat('#7a7262', 0.05, 13))
A.paint('lamp', G.p_flat('#ffcf6a', 0.03, 14))
A.paint('cloth', G.p_flat('#b8322a', 0.06, 15))
A.paint('spare', G.p_flat('#808080', 0.0, 16))

B = G.Builder()
S = 'solid'
# the cella: ridge north-south (house() ridge = local x, rot 90 puts the local -x gable to the SOUTH, facing the camera)
G.house(B, A, 0.5, 2.5, 90, 8.4, 7.4, 9.4, 15.0, ('wall', 'gable'), 'roof', porch=None, chimney=None, o=0.9,
        part=S, stone='stone_under')
# offering step before the niche: a low rough block whose sides slope out into the ground
B.set_frame(0.5, -3.6, 0)
G.flared(B, A, S, 5.6, 2.4, 3.0, 0.8, 'step', 'step', 'soil', flare=0.08)
B.set_frame()
# two lamps / offerings on the step
for lx in (-1.3, 2.3):
    E.fbox(B, A, S, lx, -3.6, 3.4, 15, 0.7, 0.7, 0.8, 'lamp', faces='nsewt')
E.fbox(B, A, S, 0.5, -3.4, 3.2, 0, 1.4, 0.9, 0.4, 'cloth', faces='nsewt')
# the marker post: a square stone pillar with a red cap, front left
G.post(B, A, S, -6.2, -4.6, 19.2, 0.85, 'post', seg=4, rot=45, cap=None)
B.set_frame(-6.2, -4.6, 45)
G.box(B, A, S, 0, 0, 2.2, 2.2, 19.0, 19.8, 'stone_dark', 'stone_dark', faces='nsewt')
B.set_frame()
E.cyl(B, A, S, -6.2, -4.6, 1.1, 19.8, 21.0, 'cap', seg=4, cap='cap')
B.set_frame(-6.2, -4.6, 45)
B.add_mesh(S, G.cone_mesh(1.5, 1.2, 20.8, 4, A, 'cap'))
B.set_frame()
# a slim cypress behind, to the north-east
G.cone_tree(B, A, 6.0, 6.5, 19.0, 2.3, 'crown', 'trunk', part=S, seed=3, tiers=3, seg=7, trunk_r=0.45, base_z=2.0)

# ground: trampled earth round the shrine and a worn path toward the front, with the contact shadow
def ground(X, Y):
    rgb, a = E.earth_patch('#76644a', '#8f7d5c', seed=21, amount=0.7, radius=10.5, sx=1.0, sy=0.9)(X, Y)
    path = G.seg_dist(X, Y, [(0.5, -3.0), (0.0, -9.0), (-1.5, -13.0)])
    a = np.maximum(a, 0.55 * E.tk.smoothstep(2.2, 0.8, path))
    return rgb, a


E.contact_decal(B, A, 'decal', 13.0, solids=(S,), ground=ground, seed=5)

SPEC = [(S, 'opaque', {}), ('decal', 'blend', {})]
NOTES = ('E3 Wayside Shrine: whitewashed gabled cella 8.4 x 7.4 (eave 9.4, ridge 15) with a red tile roof, arched '
         'lamp-lit niche on the south gable, offering step (sloping sides), stone marker post to 22, cypress 19; '
         'soft earth + shadow sheet r 13 at z 2.5.')

if __name__ == '__main__':
    E.main(NAME, B, A, SPEC, HOME, NOTES)
