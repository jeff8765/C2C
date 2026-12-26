# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VK) - Colossus of Djehutihotep (BUILDING_HZ_COLOSSUS_OF_DJEHUTIHOTEP),
LSYSTEM_2x2.

The scene of the nomarch's tomb painting at Deir el-Bersha (Wikipedia "Djehutihotep": a colossal statue of him
"nearly 6.8 metres high, being transported by 172 workers using ropes and a slide", water poured in front of the
sledge), as the pack's splash paints it: the seated white statue on its wooden sledge, a man on its knee, ropes
running forward to four files of haulers. At 2.4 units per metre the statue stands 16.3 units, the sledge 19 long;
the haulers are 4 files of 5 (the 172 shown by a token) at 1.4 x the true size so that they read at 36 px. The sledge
rides a narrow track of packed wet earth whose sides slope into the ground (on a hill it reads as an embankment).

    python scenes\\hz_wm_colossus_of_djehutihotep.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
from _r12_skyline_common import G, E, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask  # noqa: E402

NAME = 'hz_wm_colossus_of_djehutihotep'
LSYS = 'LSYSTEM_2x2'
STONE = '#e6dfcd'                     # Hatnub travertine ("alabaster"), white-cream as in the splash

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['stone', 'stone_side', 'face', 'wig', 'throne', 'throne_side', 'wood', 'wood_top',
        'track', 'track_top', 'rope', 'skin', 'kilt', 'spare1', 'spare2', 'spare3'], 128, 0, 4, 32)


def stone(base, seed, amp=0.06):
    def f(U, V, iw, ih):
        return fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]
    return f


def p_face(U, V, iw, ih):
    """The statue's face (front of the head, v 0 = top): wig band across the brow, dark eyes, the false beard."""
    col = stone(STONE, 3)(U, V, iw, ih)
    col = lay(col, '#3b342b', V < 0.22)
    col = lay(col, '#3b342b', (U < 0.12) | (U > 0.88))
    for ux in (0.35, 0.65):
        col = lay(col, '#2a241e', (np.hypot((U - ux) * 2.0, V - 0.42) < 0.06).astype(float))
    col = lay(col, '#b8ae98', box_mask(U, V, 0.44, 0.56, 0.75, 1.0))
    return col


def p_throne_side(U, V, iw, ih):
    """The throne's side: the inscription column and the panel border (dark incised lines)."""
    col = stone('#ddd5c0', 4)(U, V, iw, ih)
    col = lay(col, '#9e937c', (U < 0.06) | (U > 0.94) | (V < 0.06) | (V > 0.94))
    for uc in (0.3, 0.5, 0.7):
        col = lay(col, '#6e6553', ((np.abs(U - uc) < 0.02) & (V > 0.15) & (V < 0.85) & (np.modf(V * 9)[0] < 0.6)) * 0.8)
    return col


def p_wood(U, V, iw, ih):
    col = fill(U, '#7a5434') * (0.85 + 0.25 * noise_img(U * np.array(4.0), V, iw, ih, 0.5, 6))[..., None]
    return lay(col, '#4f3520', (np.modf(V * 3)[0] < 0.08) * 0.7)


def p_track(U, V, iw, ih):
    """Packed wet earth (the haulers poured water in front of the sledge)."""
    col = fill(U, '#7b6447') * (0.85 + 0.25 * noise_img(U, V, iw, ih, 0.25, 8))[..., None]
    return lay(col, '#5c4a35', (noise_img(U, V, iw, ih, 0.08, 9) > 0.62) * 0.6)


def p_kilt(U, V, iw, ih):
    """A hauler seen from the side (v 0 = head): dark hair, brown skin, white kilt, brown legs."""
    col = fill(U, '#8a5a3a')
    col = lay(col, '#1f1a16', V < 0.10)
    return lay(col, '#f1ede2', (V > 0.48) & (V < 0.70))


A.paint('stone', stone(STONE, 1))
A.paint('stone_side', stone('#d8d0bc', 2))
A.paint('face', p_face)
A.paint('wig', stone('#3b342b', 5, 0.08))
A.paint('throne', stone('#e2dac6', 7))
A.paint('throne_side', p_throne_side)
A.paint('wood', p_wood)
A.paint('wood_top', G.p_flat('#8a6240', 0.08, 10))
A.paint('track', p_track)
A.paint('track_top', p_track)
A.paint('rope', G.p_flat('#c2a46b', 0.05, 11))
A.paint('skin', G.p_flat('#8a5a3a', 0.06, 12))
A.paint('kilt', p_kilt)
for k in range(1, 4):
    A.paint('spare%d' % k, G.p_flat('#808080', 0.0, 20 + k))

B = G.Builder()
P = 'solid'
K = 2.4                                       # units per metre for the statue and sledge
SY = 6.0                                      # the statue's centre (north of the lot centre; the haulers to the south)

# ------------------------------------------------------------------------------------------------ track + sledge
ST = 'statue'                                 # statue + sledge: built at 2.4 u/m, then enlarged by GROW (below)
GROW = 1.3
ZS = 0.0
for x in (-2.6, 2.6):                         # the two runners (deep beams: on a hill their foot shows as timber)
    S.frustum(B, A, ST, x, SY + 1.0, (1.2, 15.0), (1.2, 15.0), -6.0, ZS + 1.2, 'wood', 'wood_top')
    E.fbox(B, A, ST, x, SY - 7.4, ZS + 1.4, 0, 1.2, 3.2, 1.2, 'wood', top='wood_top', pitch=0, faces='nsewtb')
for y in (SY - 4.0, SY + 0.5, SY + 5.0):      # cross beams
    E.fbox(B, A, ST, 0.0, y, ZS + 1.5, 0, 7.4, 1.0, 0.7, 'wood', top='wood_top')

# ------------------------------------------------------------------------------------------------ the statue
Z0 = ZS + 1.85                                # on the sledge
S.frustum(B, A, ST, 0.0, SY + 2.0, (6.2, 7.0), (6.2, 7.0), Z0, Z0 + 6.6, {'s': 'throne', 'n': 'throne', 'e': 'throne_side', 'w': 'throne_side'}, 'throne')
# the seated body: lower legs and feet in front of the throne, thighs on the seat, torso, arms on the lap
S.frustum(B, A, ST, 0.0, SY - 2.6, (4.6, 3.0), (4.4, 2.8), Z0, Z0 + 5.6, {'s': 'stone', 'n': 'stone', 'e': 'stone_side', 'w': 'stone_side'}, 'stone')
S.frustum(B, A, ST, 0.0, SY - 0.4, (4.8, 6.0), (4.8, 6.0), Z0 + 5.6, Z0 + 7.2, 'stone_side', 'stone')
S.frustum(B, A, ST, 0.0, SY + 2.0, (4.6, 3.2), (4.0, 2.4), Z0 + 6.6, Z0 + 12.4, {'s': 'stone', 'n': 'stone_side', 'e': 'stone_side', 'w': 'stone_side'}, None)
# shoulders and the wig (dark, falling to the shoulders), the head and its face
S.frustum(B, A, ST, 0.0, SY + 2.1, (5.2, 2.8), (3.4, 2.6), Z0 + 11.4, Z0 + 12.8, 'stone_side', 'stone')
S.frustum(B, A, ST, 0.0, SY + 2.3, (3.4, 3.0), (2.8, 2.6), Z0 + 11.2, Z0 + 14.6, {'s': 'wig', 'n': 'wig', 'e': 'wig', 'w': 'wig'}, 'wig')
S.frustum(B, A, ST, 0.0, SY + 1.1, (2.0, 0.4), (1.9, 0.4), Z0 + 11.8, Z0 + 14.1, 'face', 'stone', faces='s')
# the man standing on the statue's knee (pouring water / clapping the rhythm)
E.fbox(B, A, ST, 0.0, SY - 2.6, Z0 + 7.2 + 1.6, 0, 0.7, 0.6, 3.2, 'kilt', top='skin')

# enlarge statue + sledge about the sledge's centre on the ground (the haulers keep their size)
for arr in B.P[ST]['v']:
    arr[:, 0] *= GROW
    arr[:, 1] = SY + (arr[:, 1] - SY) * GROW
    arr[:, 2] *= GROW

# ------------------------------------------------------------------------------------------------ ropes and haulers
YF = SY - 9.0 * GROW                          # front of the sledge
for x in (-3.2, -1.1, 1.1, 3.2):
    E.bar(B, A, P, (x * 0.8, YF, ZS + 2.0), (x, YF - 11.5, 2.6), 0.16, 'rope', seg=3)
    for j in range(5):
        y = YF - 2.6 - j * 2.2
        # a hauler leaning forward: a body box running a little into the ground, the head on top
        E.fbox(B, A, P, x + 0.35, y, 1.0, 0, 0.75, 0.8, 4.6, 'kilt', top='skin', pitch=0)
        E.fbox(B, A, P, x + 0.35, y - 0.25, 3.6, 0, 0.6, 0.6, 0.6, 'wig', faces='nsewt')


def ground(X, Y):
    """the wet earth of the haulers' track (water poured before the sledge), under the haulers only"""
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.0, 3, 42).reshape(X.shape)
    rgb = G.C('#6e573c') * (0.85 + 0.25 * nz)[..., None]
    a = 0.6 * tk.smoothstep(3.0, 1.0, np.abs(X)) * tk.smoothstep(YF + 0.5, YF - 1.5, Y) * tk.smoothstep(-17.5, -14.0, Y)
    return rgb, a


def outline(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    wob = (tk.fbm(P3, 1 / 4.0, 2, 41).reshape(X.shape) - 0.5) * 2.5
    return tk.smoothstep(4.0, 0.5, S.rect_outside(X, Y - 1.0, 6.5, 16.5) + wob)


S.decal(B, A, 'decal', 18.0, solids=(P, ST), ground=ground, mask=outline, shade=0.5, ao_k=0.35, z=2.5, n=6)

SPEC = [(ST, 'opaque', {}), (P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_COLOSSUS_OF_DJEHUTIHOTEP',
    'art_define': 'ART_DEF_BUILDING_HZ_COLOSSUS_OF_DJEHUTIHOTEP',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.3,
    'facing': ('the statue faces -y (south), the way it is hauled; ropes and the four files of haulers run south of it. '
               'Any corner may face the camera in a city.'),
}
NOTES = ('Colossus of Djehutihotep: seated travertine statue 21 high (6.8 m at 2.4 u/m x 1.3) on a wooden sledge, a man '
         'on its knee, four ropes and four files of five haulers on a soft sheet of wet earth; no track platform.')

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('eiffel_tower', 'kremlin', 'angkor_wat'))
