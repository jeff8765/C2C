# -*- coding: ascii -*-
"""Round 10 "Strata", plan section 7 E6 - Seismic Survey Station (IMPROVEMENT_HZ_SEISMIC_SURVEY, batch GL), home CE.

A land seismic crew's station: a white recording cabin ("doghouse") on skids with an orange band and a whip antenna,
an orange vibroseis truck seen side-on with its baseplate lowered to the ground between the axles, a cable reel on a
stand, and a line of geophone stakes with orange flags along the front, joined by a dark cable painted on the soft
ground sheet with the truck's tyre tracks. Footprint 30 x 16, antenna 12 high.
Cabin, wheels, stakes and stand run on down below the ground; the baseplate's top sits just above the ground sheet.

    python scenes\\hz_impr_seismic_survey.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r10e_common as E  # noqa: E402
from _r10e_common import G  # noqa: E402
from _r8_gfx_improvements_common import C, box_mask, lay, fill, noise_img  # noqa: E402

NAME = 'hz_impr_seismic_survey'
HOME = 'CE'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['cabin', 'cabin_end', 'roof', 'body', 'cab', 'tyre', 'hub', 'steel', 'plate', 'flag', 'stake', 'reel',
        'dark', 'skid', 'spare', 'spare2'], 128, 0, 4, 32)


def p_cabin(U, V, iw, ih):
    col = fill(U, '#e9e9e4') * (0.95 + 0.06 * noise_img(U, V, iw, ih, 0.2, 2))[..., None]
    col = lay(col, '#d9661f', (V > 0.62) & (V < 0.74))
    col = lay(col, '#2c3340', box_mask(U, V, 0.12, 0.34, 0.22, 0.48))
    col = lay(col, '#9aa0a6', box_mask(U, V, 0.62, 0.80, 0.18, 0.96))
    return lay(col, '#7b7d7f', V > 0.95)


def p_body(U, V, iw, ih):
    col = fill(U, '#e07a1c') * (0.95 + 0.06 * noise_img(U, V, iw, ih, 0.2, 3))[..., None]
    return lay(col, '#2a2a2a', V > 0.88)


def p_cab(U, V, iw, ih):
    col = fill(U, '#e07a1c')
    col = lay(col, '#2b3440', box_mask(U, V, 0.10, 0.90, 0.10, 0.48))
    return lay(col, '#2a2a2a', V > 0.9)


def p_tyre(U, V, iw, ih):
    return fill(U, '#1f1f20') * (1 - 0.25 * (np.modf(U * 16)[0] < 0.3))[..., None]


def p_hub(U, V, iw, ih):
    r = np.hypot(U - 0.5, V - 0.5) * 2
    col = fill(U, '#1f1f20')
    return lay(col, '#b8b8b0', (r < 0.55).astype(float))


A.paint('cabin', p_cabin)
A.paint('cabin_end', G.p_flat('#e9e9e4', 0.04, 4))
A.paint('roof', G.p_flat('#bfc2c4', 0.05, 5))
A.paint('body', p_body)
A.paint('cab', p_cab)
A.paint('tyre', p_tyre)
A.paint('hub', p_hub)
A.paint('steel', G.p_flat('#55595e', 0.06, 6))
A.paint('plate', G.p_flat('#3a3c3f', 0.05, 7))
A.paint('flag', G.p_flat('#ff6a1a', 0.03, 8))
A.paint('stake', G.p_flat('#d8d4c8', 0.04, 9))
A.paint('reel', G.p_flat('#c33a28', 0.05, 10))
A.paint('dark', G.p_flat('#1c1c1d', 0.03, 11))
A.paint('skid', G.p_flat('#4d4f52', 0.05, 12))
A.paint('spare', G.p_flat('#808080', 0, 13))
A.paint('spare2', G.p_flat('#808080', 0, 14))

B = G.Builder()
S = 'solid'
# the recording cabin on skids, west, behind
CX, CY = -9.0, 3.0
E.ybox(B, A, S, CX, CY, 0, 7.4, 4.4, 2.8, 7.4, 'cabin_end', 'roof', front='cabin')
for sy in (-1.6, 1.6):
    E.ybox(B, A, S, CX, CY + sy, 0, 8.6, 0.6, -1.0, 2.9, 'skid', 'skid')
E.bar(B, A, S, (CX + 2.8, CY + 1.2, 7.3), (CX + 3.2, CY + 1.2, 13.2), 0.09, 'dark', seg=3)
E.fbox(B, A, S, CX - 2.0, CY + 1.0, 7.9, 0, 1.4, 1.0, 1.0, 'roof')
# the vibroseis truck, side-on, cab to the east
TX, TY = 4.0, -1.0
for wx in (-4.6, 4.4):                      # wheels: tyres on axles across the truck
    for sy in (-1.9, 1.9):
        E.cyl(B, A, S, 0, 0, 1.55, 0, 0, 'tyre', seg=9, cap='hub',
              axis=((TX + wx, TY + sy - 0.55 * np.sign(sy), 1.5), (TX + wx, TY + sy + 0.55 * np.sign(sy), 1.5)))
E.fbox(B, A, S, TX, TY, 3.4, 0, 13.0, 2.6, 0.8, 'steel')
E.fbox(B, A, S, TX + 5.2, TY, 5.4, 0, 2.6, 3.6, 3.4, 'body', top='body')
E.fbox(B, A, S, TX + 5.4, TY - 1.82, 5.6, 0, 2.2, 0.05, 2.6, 'cab', faces='s')
E.fbox(B, A, S, TX - 3.6, TY, 5.4, 0, 5.4, 3.4, 3.2, 'body', top='body')
# the vibrator: a tall actuator block between the axles on two guide columns, the baseplate pressed on the ground
E.fbox(B, A, S, TX + 0.3, TY, 6.3, 0, 2.6, 3.0, 4.6, 'body', top='steel')
for sy in (-1.0, 1.0):
    E.bar(B, A, S, (TX + 0.3, TY + sy, 2.8), (TX + 0.3, TY + sy, 8.6), 0.22, 'steel')
E.fbox(B, A, S, TX + 0.3, TY, 3.0, 0, 3.8, 3.2, 0.8, 'plate')
# cable reel on a stand, front west
RX, RY = -12.5, -4.0
E.cyl(B, A, S, 0, 0, 1.6, 0, 0, 'reel', seg=10, cap='dark', axis=((RX, RY - 1.0, 4.0), (RX, RY + 1.0, 4.0)))
for sy in (-1.2, 1.2):
    E.bar(B, A, S, (RX - 1.4, RY + sy, -2.0), (RX, RY + sy, 4.2), 0.16, 'steel', seg=4)
    E.bar(B, A, S, (RX + 1.4, RY + sy, -2.0), (RX, RY + sy, 4.2), 0.16, 'steel', seg=4)
# the geophone line: stakes with flags along the front
STAKES = [(-14.0 + 3.6 * k, -7.2 + 0.35 * np.sin(k)) for k in range(9)]
for x, y in STAKES:
    G.post(B, A, S, x, y, 4.6, 0.16, 'stake', seg=4)
    E.fbox(B, A, S, x + 0.45, y, 4.2, 0, 0.9, 0.06, 0.6, 'flag', faces='nsew')


def ground(X, Y):
    rgb, a = E.earth_patch('#6b5c46', '#857459', seed=51, amount=0.5, radius=14.0, sx=1.15, sy=0.7)(X, Y)
    for sy in (-1.9, 1.9):                          # tyre tracks running off to the east
        tr = (np.abs(Y - (TY + sy)) < 0.55) & (X > TX - 6) & (X < 17)
        rgb = np.where(tr[..., None], G.C('#4a3e2f'), rgb)
        a = np.maximum(a, 0.6 * tr * E.tk.smoothstep(17, 11, X))
    cable = G.seg_dist(X, Y, [(RX, RY)] + STAKES) < 0.22
    rgb = np.where(cable[..., None], G.C('#111111'), rgb)
    a = np.maximum(a, 0.9 * cable)
    return rgb, a


E.contact_decal(B, A, 'decal', 17.0, solids=(S,), ground=ground, seed=17, rim=0.9)

SPEC = [(S, 'opaque', {}), ('decal', 'blend', {})]
NOTES = ('E6 Seismic Survey Station: white recording cabin 7.4 x 4.4 to 7.4 on skids, whip antenna to 13.2, orange '
         'vibroseis truck 13 long (cab, body, actuator 8.6 high, baseplate lowered to z 2.6-3.4), red cable reel, 9 geophone '
         'stakes with orange flags; soft sheet r 17 at z 2.5 with tyre tracks and the geophone cable.')

if __name__ == '__main__':
    E.main(NAME, B, A, SPEC, HOME, NOTES)
