# -*- coding: ascii -*-
"""Round 10 "Strata", plan section 7 E7 - Carbon-Capture Array (IMPROVEMENT_HZ_CARBON_CAPTURE, batch GL), home CE.

A direct-air-capture unit as built since the 2010s: a wall of twelve collector boxes (two rows of six) stacked on a
steel pipe rack, each box with a big dark fan on its face toward the camera, a green header pipe along the back, and
at the east end two tall white sorbent / desorption columns with green bands and domed tops joined to the header.
Footprint 34 x 12, columns 18 high. Rack legs and columns run on down to z = -20.

    python scenes\\hz_impr_carbon_capture.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r10e_common as E  # noqa: E402
from _r10e_common import G  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img  # noqa: E402

NAME = 'hz_impr_carbon_capture'
HOME = 'CE'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['fan', 'box', 'box_top', 'rack', 'pipe', 'column', 'col_top', 'dark', 'spare'], 128, 0, 4, 32)


def p_fan(U, V, iw, ih):
    """a collector's face: light grey frame, a round dark fan with a pale hub and grille rings"""
    col = fill(U, '#dfe2e0') * (0.95 + 0.05 * noise_img(U, V, iw, ih, 0.3, 2))[..., None]
    r = np.hypot(U - 0.5, V - 0.5) * 2
    col = lay(col, '#9ea3a3', ((r > 0.84) & (r < 0.92)).astype(float))
    col = lay(col, '#1e2326', (r < 0.84).astype(float))
    ang = np.arctan2(V - 0.5, U - 0.5)
    blade = (np.modf((ang / (2 * np.pi) + 0.6 * r) * 5)[0] < 0.42) & (r < 0.80) & (r > 0.2)
    col = lay(col, '#3a4146', blade.astype(float))
    col = lay(col, '#c9cdcc', (r < 0.2).astype(float))
    col = lay(col, '#5b6266', ((np.abs(np.modf(r * 4)[0] - 0.5) < 0.04) & (r < 0.84)).astype(float) * 0.6)
    return lay(col, '#8d9292', ((U < 0.04) | (U > 0.96) | (V < 0.04) | (V > 0.96)).astype(float))


def p_column(U, V, iw, ih):
    col = fill(U, '#eef0ee') * (0.95 + 0.05 * noise_img(U, V, iw, ih, 0.3, 5))[..., None]
    col = lay(col, '#2f8a57', ((np.abs(V - 0.18) < 0.035) | (np.abs(V - 0.55) < 0.035)).astype(float))
    col = lay(col, '#c4c8c6', (np.modf(U * 8)[0] < 0.04).astype(float) * 0.7)
    return col


A.paint('fan', p_fan)
A.paint('box', G.p_flat('#d6d9d7', 0.04, 3))
A.paint('box_top', G.p_flat('#c4c8c6', 0.05, 4))
A.paint('rack', G.p_flat('#4f565c', 0.06, 6))
A.paint('pipe', G.p_flat('#2f8a57', 0.06, 7))
A.paint('column', p_column)
A.paint('col_top', G.p_flat('#d7dad8', 0.05, 8))
A.paint('dark', G.p_flat('#26292b', 0.04, 9))
A.paint('spare', G.p_flat('#808080', 0, 10))

B = G.Builder()
S = 'solid'
X0, NB, BW, BD, BH = -16.0, 6, 4.5, 4.4, 4.3      # first box's west edge, boxes per row, box width / depth / height
Z0 = 4.0                                             # top of the rack = bottom of the first row
for row in range(2):
    z = Z0 + row * BH
    for k in range(NB):
        x = X0 + BW * (k + 0.5)
        E.fbox(B, A, S, x, 0.0, z + BH / 2, 0, BW - 0.25, BD, BH - 0.2, 'box', top='box_top', faces='ewt' if row else 'ew')
        E.fbox(B, A, S, x, -BD / 2 - 0.01, z + BH / 2, 0, BW - 0.25, 0.02, BH - 0.2, 'fan', faces='s')
        E.fbox(B, A, S, x, BD / 2 + 0.01, z + BH / 2, 0, BW - 0.25, 0.02, BH - 0.2, 'fan', faces='n')
# the rack: a deck frame and legs that run into the ground
E.fbox(B, A, S, X0 + NB * BW / 2, 0, Z0 - 0.4, 0, NB * BW + 0.6, BD + 0.8, 0.8, 'rack')
for k in range(4):
    x = X0 + 0.4 + k * (NB * BW - 0.8) / 3
    for sy in (-1, 1):
        G.post(B, A, S, x, sy * (BD / 2 + 0.1), Z0 - 0.6, 0.32, 'rack', seg=4)
    E.bar(B, A, S, (x, -BD / 2, 0.4), (x, BD / 2, Z0 - 0.8), 0.12, 'rack', seg=3)
# the header pipe along the back and the two columns at the east end
CXS = [(14.6, -2.2, 2.0), (14.9, 2.6, 2.0)]
E.cyl(B, A, S, 0, 0, 0.7, 0, 0, 'pipe', seg=7, cap='pipe', axis=((X0 + 0.5, BD / 2 + 1.3, 6.0), (14.9, BD / 2 + 1.3, 6.0)))
for k in range(0, NB, 2):
    x = X0 + BW * (k + 0.5)
    E.bar(B, A, S, (x, BD / 2, 6.0), (x, BD / 2 + 1.3, 6.0), 0.4, 'pipe', seg=5)
for (x, y, r) in CXS:
    E.cyl(B, A, S, x, y, r, -20.0, 15.8, 'column', seg=10)
    B.set_frame(x, y, 0)
    B.add_mesh(S, G.cone_mesh(r, 2.2, 15.8, 10, A, 'col_top'))
    B.set_frame()
    E.bar(B, A, S, (x, y, 16.8), (x, y, 18.0), 0.25, 'dark', seg=4)
E.bar(B, A, S, (14.9, BD / 2 + 1.3, 6.0), (14.9, 2.6, 6.0), 0.7, 'pipe', seg=7)
E.bar(B, A, S, (14.6, -2.2 + 1.9, 10.0), (14.9, 2.6 - 1.9, 10.0), 0.5, 'pipe', seg=6)


E.contact_decal(B, A, 'decal', 19.0, solids=(S,), seed=19, rim=0.9,
                ground=E.earth_patch('#6f6a5e', '#86806f', seed=61, amount=0.55, radius=17.0, sx=1.1, sy=0.55))

SPEC = [(S, 'opaque', {}), ('decal', 'blend', {})]
NOTES = ('E7 Carbon-Capture Array: 2 x 6 collector boxes 4.5 x 4.4 x 4.3 with dark fans (both faces) on a steel rack '
         '(deck at 4), green header pipe, two white sorbent columns r 2 with green bands to 18; soft sheet r 19.')

if __name__ == '__main__':
    E.main(NAME, B, A, SPEC, HOME, NOTES)
