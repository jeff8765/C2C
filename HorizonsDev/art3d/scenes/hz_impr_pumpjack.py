# -*- coding: ascii -*-
"""Round 10 "Strata", plan section 7 E5 - Pumpjack (IMPROVEMENT_HZ_PUMPJACK, batch GL), home CE.

A beam pump ("nodding donkey") seen side-on, static with the walking beam half raised: the samson post (an A-frame
of two legs and a rear brace), the dark walking beam on its saddle, the red horsehead at the west end with the bridle
cables down to the polished rod and the wellhead, at the east end the pitman arms down to the cranks with their red
counterweights, the gear reducer on its pedestal and the motor; a small white stock tank behind. Footprint 26 x 12,
beam top 20. Legs, pedestal and tank run on down to z = -20; the wellhead pipe too.

    python scenes\\hz_impr_pumpjack.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r10e_common as E  # noqa: E402
from _r10e_common import G  # noqa: E402

NAME = 'hz_impr_pumpjack'
HOME = 'CE'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['beam', 'head', 'frame', 'steel', 'cable', 'tank', 'tank_top', 'gear', 'motor', 'well', 'dark', 'spare'],
       128, 0, 4, 32)
A.paint('beam', G.p_flat('#34373c', 0.06, 2))
A.paint('head', G.p_flat('#c0412a', 0.06, 3))
A.paint('frame', G.p_flat('#5f6670', 0.06, 4))
A.paint('steel', G.p_flat('#8b9198', 0.06, 5))
A.paint('cable', G.p_flat('#1d1d1f', 0.03, 6))
A.paint('tank', G.p_corrugated('#e3e2dc', 7, ribs=14))
A.paint('tank_top', G.p_flat('#c9c8c0', 0.05, 8))
A.paint('gear', G.p_flat('#3e4248', 0.06, 9))
A.paint('motor', G.p_flat('#2f5c86', 0.06, 10))
A.paint('well', G.p_flat('#6f7378', 0.06, 11))
A.paint('dark', G.p_flat('#26272a', 0.04, 12))
A.paint('spare', G.p_flat('#808080', 0.0, 13))

B = G.Builder()
S = 'solid'
PIV = np.array([-1.0, 0.0, 15.0])          # the saddle bearing on top of the samson post
PITCH = -11.0                               # degrees; negative: the west (horsehead) end is up = beam half raised
L_W, L_E = 10.0, 9.0                        # beam length west / east of the pivot
c, s = math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH))


def on_beam(t, h=0.0):
    """point on the beam's centre line t units east of the pivot (negative = west), h above it"""
    return PIV + np.array([t * c - h * s, 0.0, t * s + h * c]) + np.array([0, 0, 0.9])


# samson post: two legs spread across the beam and a rear brace
for sy in (-1, 1):
    E.bar(B, A, S, (PIV[0] - 1.2, sy * 3.4, -6.0), PIV + [0, sy * 0.45, 0.0], 0.38, 'frame')
E.bar(B, A, S, (PIV[0] + 5.0, 0.0, -6.0), PIV + [0.3, 0, 0.0], 0.34, 'frame')
E.fbox(B, A, S, PIV[0], 0, PIV[2] + 0.2, 0, 1.6, 1.4, 1.0, 'steel')
# the walking beam
mid = (L_E - L_W) / 2.0
p = on_beam(mid)
E.fbox(B, A, S, p[0], p[1], p[2], 0, L_W + L_E, 0.9, 1.7, 'beam', pitch=PITCH)
# the horsehead: a curved D-shaped plate at the west end, centred on the beam, its arc toward the well
HR = 4.2
end = on_beam(-L_W)
cen = end + np.array([0.6, 0, 0])
angs = np.radians(np.linspace(95, 265, 9)) + math.radians(PITCH)
arc = np.array([cen + HR * np.array([math.cos(a), 0, math.sin(a)]) * np.array([1, 0, 1]) for a in angs])
for sy in (-0.7, 0.7):
    pts = arc + [0, sy, 0]
    B.poly(S, np.vstack([pts, [cen + [0, sy, 0]]]), G.rect_uv(A.uv('head'), np.linspace(0, 1, 10), np.r_[np.linspace(0, 1, 9), 0.5]),
           out=(0, sy, 0), local=False)
for k in range(len(arc) - 1):
    a, b = arc[k], arc[k + 1]
    quad = np.array([a + [0, -0.7, 0], b + [0, -0.7, 0], b + [0, 0.7, 0], a + [0, 0.7, 0]])
    o = (a + b) / 2 - cen
    B.poly(S, quad, G.quad_uv(A.uv('head')), out=o, local=False)
for a in (arc[0], arc[-1]):
    quad = np.array([a + [0, -0.7, 0], cen + [0, -0.7, 0], cen + [0, 0.7, 0], a + [0, 0.7, 0]])
    B.poly(S, quad, G.quad_uv(A.uv('head')), out=(1, 0, 0), local=False)
# bridle: two cables from the bottom of the arc down to the carrier bar, then the polished rod into the wellhead
WX = float(arc[:, 0].min()) + 0.2
low = cen[2] - HR * 0.75
for sy in (-0.45, 0.45):
    E.bar(B, A, S, (WX, sy, low + 2.2), (WX, sy, 7.6), 0.09, 'cable', seg=3)
E.fbox(B, A, S, WX, 0, 7.5, 0, 0.6, 1.4, 0.35, 'steel')
E.bar(B, A, S, (WX, 0, 7.4), (WX, 0, 4.4), 0.12, 'steel', seg=4)
E.cyl(B, A, S, WX, 0, 0.55, -4.0, 4.4, 'well', seg=6, cap='dark')
E.fbox(B, A, S, WX, 0, 3.5, 0, 2.2, 0.7, 0.7, 'well')
E.cyl(B, A, S, WX, 0, 0.9, 2.6, 3.4, 'well', seg=6, cap='well')
# east end: pitman arms down to the crank pins, cranks with counterweights, gear reducer, motor
CR = np.array([PIV[0] + 7.6, 0.0, 6.4])          # crank shaft
ee = on_beam(L_E - 0.4, -0.6)
for sy in (-1.55, 1.55):
    pin = CR + np.array([-1.6, sy, 1.6])
    E.bar(B, A, S, ee + [0, sy * 0.75, 0], pin, 0.18, 'steel')
    E.bar(B, A, S, (ee[0], 0.0, ee[2]), ee + [0, sy * 0.75, 0], 0.16, 'steel')
    E.fbox(B, A, S, CR[0] + 0.9, sy * 1.1, CR[2] - 0.6, 0, 4.2, 0.6, 2.6, 'head', pitch=35)
    E.fbox(B, A, S, CR[0] - 0.5, sy * 1.1, CR[2] + 0.6, 0, 3.4, 0.4, 0.8, 'steel', pitch=35)
E.ybox(B, A, S, CR[0], 0, 0, 2.6, 2.0, -1.0, CR[2] + 0.8, 'gear', 'gear')
E.fbox(B, A, S, CR[0], 0, CR[2], 0, 0.7, 2.6, 0.7, 'steel')
E.ybox(B, A, S, CR[0] + 3.4, 0, 0, 2.2, 1.8, -1.0, 3.2, 'frame', 'frame')
E.cyl(B, A, S, 0, 0, 0.9, 0, 0, 'motor', seg=7, cap='motor', axis=((CR[0] + 2.6, 0, 4.2), (CR[0] + 4.6, 0, 4.2)))
# the stock tank behind (north)
E.cyl(B, A, S, 4.0, 4.6, 2.3, -6.0, 7.2, 'tank', seg=10, cap='tank_top')
E.bar(B, A, S, (WX + 0.4, 0.3, 3.2), (WX + 2.0, 3.2, 3.2), 0.18, 'well', seg=4)
E.bar(B, A, S, (WX + 2.0, 3.2, 3.2), (1.8, 4.6, 3.2), 0.18, 'well', seg=4)


def pad(X, Y):
    rgb, a = E.earth_patch('#5e5446', '#776b58', seed=41, amount=0.7, radius=11.0, sx=1.25, sy=0.7)(X, Y)
    stain = np.hypot((X - WX) / 2.2, Y / 2.0) < 1
    rgb = np.where(stain[..., None], G.C('#2a2622'), rgb)
    return rgb, np.maximum(a, 0.8 * stain)


E.contact_decal(B, A, 'decal', 15.0, solids=(S,), ground=pad, seed=13, rim=0.85)

SPEC = [(S, 'opaque', {}), ('decal', 'blend', {})]
NOTES = ('E5 Pumpjack: samson post A-frame to 15, dark walking beam 19 long pitched 11 degrees (west end up = half '
         'raised), red horsehead with bridle, polished rod and wellhead, pitman arms, cranks with red counterweights, '
         'gear reducer, blue motor, white stock tank r 2.3 to 7.2; soft gravel pad + oil stain sheet r 15 at z 2.5.')

if __name__ == '__main__':
    E.main(NAME, B, A, SPEC, HOME, NOTES)
