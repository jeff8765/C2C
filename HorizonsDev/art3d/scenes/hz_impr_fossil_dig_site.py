# -*- coding: ascii -*-
"""Round 10 "Strata", plan section 7 E2 - Fossil Dig Site (live IMPROVEMENT_FOSSIL_DIG_SITE, art only), home CN.
Replaces the plot-filling ForestPreserve.nif stand-in, which cannot share a tile.

E1's painted stepped pit in pale sandstone and grey mudstone, a skeleton laid open on its floor (spine, ribs, a skull,
the long bones - painted, cream on grey), three white plaster-jacketed blocks lying in and beside the pit (how
palaeontologists lift big bones: burlap and plaster round a block of rock), a timber tripod hoist 16 high with a
chain and a jacket hanging from it, a pale spoil heap, a red tool chest. Footprint 30 x 26, 16 high.
Solids run on down to z = -20; heaps and jackets are lumpy forms sunk into the ground; all rise above the ground
sheet at z 2.5.

    python scenes\\hz_impr_fossil_dig_site.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r10e_common as E  # noqa: E402
from _r10e_common import G, tk  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402

NAME = 'hz_impr_fossil_dig_site'
HOME = 'CN'
PIT = (-1.0, -1.0, 17.0, 12.0)

A = G.Atlas(256)
A.add('decal', 0, 0, 160, 160, pad=4)
A.grid(['plaster', 'pole', 'spoil', 'chain', 'chest', 'dark', 'rope', 'spare'], 160, 0, 3, 32)
A.paint('plaster', G.p_flat('#efeae0', 0.07, 2, scale=0.6))
A.paint('pole', G.p_flat('#6e5236', 0.1, 3))
A.paint('spoil', G.p_flat('#b5a587', 0.16, 4, scale=0.5))
A.paint('chain', G.p_flat('#3a3a3c', 0.05, 5))
A.paint('chest', G.p_flat('#a3342a', 0.06, 6))
A.paint('dark', G.p_flat('#2d2a26', 0.05, 7))
A.paint('rope', G.p_flat('#c9b07a', 0.08, 8))
A.paint('spare', G.p_flat('#808080', 0.0, 9))

B = G.Builder()
S = 'solid'
cx, cy, w, d = PIT
# plaster jackets: two in the pit (half dug free), one lifted out beside it
for (x, y, rx, ry, rot) in ((cx + 4.5, cy + 2.0, 2.6, 1.7, 20), (cx - 4.0, cy - 2.5, 2.0, 1.5, -35)):
    B.set_frame(x, y, rot)
    B.add_mesh(S, G.lumpy(rx * 1.15, ry * 1.15, 5.6, -0.6, 8, 4, A, 'plaster', amp=0.10, seed=int(x * 7) % 13))
    B.set_frame()
B.set_frame(11.0, -8.5, 70)
B.add_mesh(S, G.lumpy(2.4, 1.8, 4.6, -0.4, 8, 4, A, 'plaster', amp=0.12, seed=5))
B.set_frame()
# the tripod hoist over the pit, three poles meeting at 16, a chain and a hanging jacket
TOP = np.array([cx + 1.0, cy + 0.5, 16.0])
for ang in (90.0, 210.0, 330.0):
    t = np.radians(ang)
    foot = TOP + np.array([7.2 * np.cos(t), 6.4 * np.sin(t), 0.0])
    foot[2] = -6.0
    E.bar(B, A, S, foot, TOP + [0, 0, 0.8], 0.36, 'pole', seg=4)
E.bar(B, A, S, TOP - [0, 0, 0.2], TOP - [0, 0, 6.2], 0.16, 'chain', seg=3)
E.fbox(B, A, S, TOP[0], TOP[1], 7.6, 15, 3.6, 2.4, 2.4, 'plaster', faces='nsewtb')
for sx in (-1, 1):
    E.bar(B, A, S, TOP - [0, 0, 6.2], (TOP[0] + sx * 1.6, TOP[1], 8.7), 0.1, 'rope', seg=3)
# a pale spoil heap to the east and a red tool chest at the front
B.set_frame(13.0, 4.0, 0)
B.add_mesh(S, G.lumpy(5.6, 4.6, 9.5, -3.6, 9, 5, A, 'spoil', amp=0.16, seed=9))
B.set_frame()
E.ybox(B, A, S, -11.5, -8.6, 12, 3.2, 1.8, -1.0, 3.7, 'chest', 'chest')


def skeleton(X, Y, flo):
    """cream bones on the pit floor: a curved spine with ribs, a skull, two long limb bones"""
    t = np.linspace(-6.5, 5.5, 60)
    spine = np.stack([cx + t, cy + 0.2 + 1.2 * np.sin(t / 3.2)], 1)
    dsp = G.seg_dist(X, Y, spine)
    m = dsp < 0.38
    for k in range(9):
        x0 = cx - 4.5 + 1.05 * k
        y0 = cy + 0.2 + 1.2 * np.sin((x0 - cx) / 3.2)
        for sg in (-1, 1):
            rib = [(x0, y0), (x0 + 0.5, y0 + sg * 1.6), (x0 + 0.2, y0 + sg * 2.6)]
            m |= G.seg_dist(X, Y, rib) < 0.22
    m |= np.hypot((X - (cx - 7.6)) / 1.3, (Y - (cy - 0.6)) / 0.85) < 1
    for a, b in (((cx + 2.0, cy - 2.6), (cx + 5.2, cy - 4.3)), ((cx - 2.0, cy + 2.8), (cx + 0.8, cy + 4.4))):
        m |= G.seg_dist(X, Y, [a, b]) < 0.45
    P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P, 1 / 0.6, 2, 17).reshape(X.shape)
    rgb = np.broadcast_to(C('#ece2c4'), X.shape + (3,)) * (0.85 + 0.25 * nz)[..., None]
    halo = (G.seg_dist(X, Y, spine) < 0.7) & ~m
    rgb = np.where(halo[..., None], C('#5c5446'), rgb)
    return rgb, ((m | halo) & flo).astype(float)


E.contact_decal(B, A, 'decal', 18.0, solids=(S,), seed=8, rim=0.92,
                ground=E.dig_pit(cx, cy, w, d, steps=2, step_w=1.5, floor='#8d8679', walls=('#c7b48e', '#a89a80'),
                                 rim='#c4b393', spoil='#bfae8d', grid=False, floor_fn=skeleton, seed=12, margin=5.0))

SPEC = [(S, 'opaque', {}), ('decal', 'blend', {})]
NOTES = ('E2 Fossil Dig Site: painted stepped pit 17 x 12 in pale sandstone with a skeleton on its grey floor, two '
         'plaster jackets in the pit + one beside it, timber tripod hoist to 16.8 with chain and a hanging jacket, '
         'pale spoil mound, red tool chest; soft ground sheet r 18 at z 2.5.')

if __name__ == '__main__':
    E.main(NAME, B, A, SPEC, HOME, NOTES)
