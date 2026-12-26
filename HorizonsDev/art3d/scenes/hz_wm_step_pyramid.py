# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VK) - Step Pyramid of Djoser (BUILDING_HZ_STEP_PYRAMID), LSYSTEM_3x3.

Version 2 (2026-12-01 evening, DECISIONS_R12 20): the probe's 4x4 complex (pyramid + 52 x 62 enclosure + court)
drew well on flat ground but stood as a raised box with a dark skirt on a hill, lost its 4x4 lot in crowded cities
and let the city's wheat grow through its court. Now: the pyramid ALONE on a 54 x 54 lot plus one low fragment of
the panelled enclosure - the real gate in the south-east (two towers, a few metres of wall with a bastion) - and only
a contact shadow round the foot (sources and arithmetic: staging\\VK\\_work\\notes_VK.md, wave1_VK.md).
* six battered steps of pale limestone, base 40 (E-W) x 36 (N-S) - the real 121 x 109 m at 0.33 units per metre - and
  21 high (62.5 m -> 20.6), top platform about 30 percent of the base width;
* the bottom step's battered face runs on down to z = -20 IN THE SAME MASONRY: on a hill city the exposed foot reads
  as more pyramid, not as a skirt (calibration rule (c) in _r12_skyline_common.py);
* the gate fragment: 3.8 high (10.5 m), whitish, vertical panelling in the texture, its buried part the same wall.

    python scenes\\hz_wm_step_pyramid.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
from _r12_skyline_common import G, E, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask, h1  # noqa: E402

NAME = 'hz_wm_step_pyramid'
LSYS = 'LSYSTEM_3x3'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['step_face', 'step_face2', 'step_face3', 'step_top', 'step_base', 'wall', 'wall_top', 'door',
        'gate', 'spare1', 'spare2', 'spare3', 'spare4', 'spare5', 'spare6', 'spare7'], 128, 0, 4, 32)

LIME = '#c8b285'


def p_step_face(base, seed):
    """A battered step face (v 0 = top): coursed limestone blocks, darker toward the foot, the shadowed lip under the
    tread above (carries the steps in the texture: from the south-east every face is sun-lit)."""
    def f(U, V, iw, ih):
        rows = 5
        row = np.floor(V * rows)
        fr = V * rows - row
        cj = np.modf(U * 9 + 0.5 * (row % 2))[0]
        col = fill(U, base) * (1 + 0.10 * (h1(row * 7 + np.floor(U * 9 + 0.5 * (row % 2)), seed) - 0.5))[..., None]
        col *= (0.93 + 0.12 * noise_img(U, V, iw, ih, 0.25, seed))[..., None]
        col = lay(col, C(base) * 0.80, ((fr > 0.88) | (cj < 0.04)) * 0.7)
        col *= (1.0 - 0.10 * V)[..., None]
        col = lay(col, C(base) * 0.55, V < 0.16)
        return lay(col, C(base) * 0.75, (V >= 0.16) & (V < 0.24))
    return f


def p_step_base(U, V, iw, ih):
    """The buried continuation of the bottom step (seen only on a hill): the same coursed limestone, rougher and a
    little darker, no lip."""
    rows = 8
    row = np.floor(V * rows)
    fr = V * rows - row
    col = fill(U, '#b9a37a') * (1 + 0.12 * (h1(row * 5 + np.floor(U * 7 + 0.5 * (row % 2)), 21) - 0.5))[..., None]
    col *= (0.9 + 0.16 * noise_img(U, V, iw, ih, 0.25, 22))[..., None]
    return lay(col, '#9a8762', (fr > 0.86) * 0.7)


def p_tread(U, V, iw, ih):
    return fill(U, '#f1e8cf') * (0.94 + 0.10 * noise_img(U, V, iw, ih, 0.3, 4))[..., None]


def p_wall(base, doors=False, seed=0):
    """The enclosure wall (v 0 = top): vertical recessed panels (the 'palace facade'); doors: a false double door."""
    def f(U, V, iw, ih):
        col = fill(U, base) * (0.95 + 0.08 * noise_img(U, V, iw, ih, 0.3, seed))[..., None]
        ph = np.modf(U * 5)[0]
        col = lay(col, C(base) * 0.72, ((ph > 0.42) & (ph < 0.58) & (V > 0.10)) * 0.9)
        col = lay(col, C(base) * 0.86, ((ph > 0.30) & (ph < 0.70) & (V > 0.10)) * 0.5)
        col = lay(col, C(base) * 1.05, V < 0.07)
        if doors:
            col = lay(col, '#8a7d62', box_mask(U, V, 0.30, 0.70, 0.30, 1.0))
            col = lay(col, '#5e5442', box_mask(U, V, 0.36, 0.64, 0.36, 1.0))
        return col
    return f


def p_gate(U, V, iw, ih):
    col = p_wall('#ece6d6', seed=13)(U, V, iw, ih)
    return lay(col, '#2e2820', box_mask(U, V, 0.34, 0.66, 0.40, 1.0))


A.paint('step_face', p_step_face(LIME, 1))
A.paint('step_face2', p_step_face('#c2ab7c', 2))
A.paint('step_face3', p_step_face('#cdb98e', 3))
A.paint('step_top', p_tread)
A.paint('step_base', p_step_base)
A.paint('wall', p_wall('#f0ebdd', seed=5))
A.paint('wall_top', G.p_flat('#d6cdb6', 0.05, 7))
A.paint('door', p_wall('#f3eee2', doors=True, seed=9))
A.paint('gate', p_gate)
for k in range(1, 8):
    A.paint('spare%d' % k, G.p_flat('#808080', 0.0, 30 + k))

B = G.Builder()
P = 'solid'

# ------------------------------------------------------------------------------------------------ the pyramid
PX, PY = -2.0, 2.5
BX, BY = 40.0, 36.0
HEIGHTS = [3.9, 3.7, 3.5, 3.3, 3.2, 3.0]           # 20.6: the lower steps a little taller, as at Saqqara
BATTER = 0.28
TOP_FRAC = 0.30
tread = (BX * (1 - TOP_FRAC) / 2 - BATTER * sum(HEIGHTS)) / (len(HEIGHTS) - 1)
z = 0.0
sx, sy = BX, BY
faces = ['step_face', 'step_face2', 'step_face3']
for k, h in enumerate(HEIGHTS):
    tx, ty = sx - 2 * BATTER * h, sy - 2 * BATTER * h
    S.frustum(B, A, P, PX, PY, (sx, sy), (tx, ty), z, z + h, faces[k % 3], 'step_top',
              under='step_base', base=(G.BASE if k == 0 else None))
    z += h
    sx, sy = tx - 2 * tread, ty - 2 * tread
PYR_TOP = z

# ------------------------------------------------------------------------------------------------ gate fragment
ZW = 3.8
T = 1.4
GX, GY = 21.0, -16.0                     # the east wall's south end, south-east of the pyramid
# a stub of the east wall running north from the gate, with one bastion, and the corner turning west
B.set_frame()
E.ybox(B, A, P, GX, GY + 7.0, 0, T, 9.0, G.ZB, ZW, 'wall', 'wall_top', base=G.BASE)            # wall stub (north of gate)
E.ybox(B, A, P, GX + 0.9, GY + 8.0, 0, 0.8, 2.6, G.ZB, ZW + 0.3, 'door', 'wall_top', base=G.BASE)   # bastion, false door
E.ybox(B, A, P, GX, GY - 4.5, 0, T, 4.0, G.ZB, ZW, 'wall', 'wall_top', base=G.BASE)            # stub south of the gate
E.ybox(B, A, P, GX - 4.0, GY - 6.5, 0, 9.4, T, G.ZB, ZW, 'wall', 'wall_top', base=G.BASE)      # the corner, turning west
for dy in (-2.2, 2.2):                                                                        # the two gate towers
    E.ybox(B, A, P, GX + 0.6, GY + dy, 0, 2.6, 2.0, G.ZB, ZW + 1.4, 'gate', 'wall_top', base=G.BASE)
E.ybox(B, A, P, GX + 0.2, GY, 0, 1.6, 2.4, G.ZB, ZW + 0.6, 'gate', 'wall_top', base=G.BASE)


# ------------------------------------------------------------------------------------------------ contact shadow
def outline(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    wob = (tk.fbm(P3, 1 / 5.0, 2, 31).reshape(X.shape) - 0.5) * 3.0
    pyr = tk.smoothstep(4.5, 0.5, S.rect_outside(X - PX, Y - PY, BX / 2, BY / 2) + wob)
    gate = tk.smoothstep(3.5, 0.5, S.rect_outside(X - (GX - 2.0), Y - (GY + 1.0), 6.5, 8.5) + wob)
    return np.maximum(pyr, gate)


S.decal(B, A, 'decal', 27.0, solids=(P,), ground=None, mask=outline, shade=0.5, ao_k=0.35, z=2.5, n=8)

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_STEP_PYRAMID',
    'art_define': 'ART_DEF_BUILDING_HZ_STEP_PYRAMID',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.0,
    'facing': ('the pyramid is square-ish and reads from every side; its long side faces -y (south); the gate fragment '
               'stands at the south-east corner (+x, -y), as the real gate is at the south end of the east wall. The '
               'city layout shows any corner to the camera.'),
}
NOTES = ('Step Pyramid of Djoser v2 (3x3): six battered limestone steps %.0f x %.0f, %.1f high, the foot running on '
         'down in the same masonry; low gate fragment (two towers, wall stubs, one bastion with a false door) at the '
         'south-east; contact shadow only (z 2.5), no court, no enclosure.' % (BX, BY, PYR_TOP))

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('stonehenge', 'taj_mahal', 'kremlin'))
