# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VL, r12-model-b) - Great Ball Court (BUILDING_HZ_GREAT_BALL_COURT),
lot LSYSTEM_3x3 (54 x 54 world units; the candidate list said 4x2, decision 20 allows only 2x2 / 3x3).

The Great Ball Court of Chichen Itza (en.wikipedia.org "Chichen Itza", staging\\VL\\_work\\refs\\wp_Chichen_Itza.txt:
"the largest and best preserved ball court in ancient Mesoamerica. It measures 168 by 70 meters"; "At one end ...
the North Temple ... small masonry building"; "At the south end is another, much bigger temple, but in ruins";
"Built into the east wall are the Temples of the Jaguar. The Upper Temple of the Jaguar overlooks the ball court and
has an entrance guarded by two, large columns carved in the feathered serpent motif"). The playing alley of about
96 x 30 m between walls about 8 m high with sloping benches at their foot and a stone ring high on each wall are
commonly given figures (not in the fetched page). Plan 0.3 units per metre (168 m -> 50 units along y = north),
heights x 2.5 so that the walls read at game zoom (a true 8 m wall at 0.3 would be under two pixels):
* two long platform walls 28.5 units, 6.5 high, the sloping bench (talud) at the inner foot, a stone ring on each
  inner face; the alley 11 units wide between them is left to the city's ground with a soft shadow sheet;
* the Upper Temple of the Jaguar on the south end of the east wall: a stepped base, the temple with two pale serpent
  columns in its dark doorway and a red-painted frieze (the pack's splash);
* the small North Temple and the larger ruined South Temple (platform and stumps of columns) at the ends.
Pale limestone. NO ground plate, no court platform; every block runs on down in its own stone.

    python scenes\\hz_wm_great_ball_court.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
import _r12_skyline_b as SB  # noqa: E402
from _r12_skyline_common import G, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask  # noqa: E402

NAME = 'hz_wm_great_ball_court'
LSYS = 'LSYSTEM_3x3'
LIME = '#d8cdb3'
DARK = '#2c261f'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['wall_in', 'wall_out', 'wall_end', 'bench', 'wall_top', 'ring', 'step', 'step_top',
        'temple', 'temple_door', 'frieze', 'roof', 'column', 'ruin', 'ruin_top', 'spare'], 128, 0, 4, 32)


def lime(U, V, iw, ih, base=LIME, seed=0, amp=0.08):
    col = fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]
    return col * (1 - 0.06 * (np.modf(V * 8)[0] > 0.9))[..., None]


def p_wall_in(U, V, iw, ih):
    """The inner face of a court wall (v 0 = top): ashlar, a carved moulding at the top, relief panels as faint
    darker bands, a darker foot where the bench meets it."""
    col = lime(U, V, iw, ih, seed=1)
    col = lay(col, '#efe7d4', (V < 0.06) * 1.0)
    col = lay(col, '#9c917b', ((V >= 0.06) & (V < 0.1)) * 1.0)
    col = lay(col, C(LIME) * 0.85, (np.abs(np.modf(U * 6)[0] - 0.5) < 0.02) * 1.0)
    return lay(col, C(LIME) * 0.72, (V > 0.92) * 1.0)


def p_wall_out(U, V, iw, ih):
    col = lime(U, V, iw, ih, base='#cfc3a8', seed=2)
    col = lay(col, '#e8dfca', (V < 0.06) * 1.0)
    return lay(col, '#8e836d', ((V >= 0.06) & (V < 0.1)) * 1.0)


def p_bench(U, V, iw, ih):
    """The sloping bench: carved relief processions as a dotted darker band."""
    col = lime(U, V, iw, ih, base='#cbbf a4'.replace(' ', ''), seed=3)
    figs = (np.abs(np.modf(U * 14)[0] - 0.5) < 0.18) & (V > 0.3) & (V < 0.75)
    return lay(col, '#9d9077', figs * 0.7)


def p_ring(U, V, iw, ih):
    return lay(lime(U, V, iw, ih, base='#e3dac6', seed=4), '#a39880', (V > 0.7) * 1.0)


def p_step(U, V, iw, ih):
    col = lime(U, V, iw, ih, base='#d2c6ab', seed=5)
    ph = np.modf(V * 4)[0]
    col = lay(col, '#efe6d2', (ph < 0.15) * 1.0)
    return lay(col, '#8b7f68', (ph > 0.8) * 1.0)


def p_temple_door(U, V, iw, ih):
    """The Upper Temple of the Jaguar's front (v 0 = top): red frieze band, dark doorway split by two pale serpent
    columns."""
    col = lime(U, V, iw, ih, base='#ddd2b9', seed=6)
    col = lay(col, '#a5432c', (V < 0.32) * 1.0)
    col = lay(col, '#d9b25a', ((V > 0.12) & (V < 0.18)) * 1.0)
    col = lay(col, DARK, box_mask(U, V, 0.12, 0.88, 0.42, 1.0))
    for uc in (0.37, 0.63):
        col = lay(col, '#e9e0cc', box_mask(U, V, uc - 0.06, uc + 0.06, 0.40, 1.0))
    return col


def p_temple(U, V, iw, ih):
    col = lime(U, V, iw, ih, base='#ddd2b9', seed=7)
    col = lay(col, '#a5432c', (V < 0.32) * 1.0)
    return lay(col, '#d9b25a', ((V > 0.12) & (V < 0.18)) * 1.0)


def p_column(U, V, iw, ih):
    col = lime(U, V, iw, ih, base='#cfc4aa', seed=8)
    return lay(col, '#8c816b', (np.abs(np.modf(U * 4)[0] - 0.5) > 0.44) * 1.0)


A.paint('wall_in', p_wall_in)
A.paint('wall_out', p_wall_out)
A.paint('wall_end', p_wall_out)
A.paint('bench', p_bench)
A.paint('wall_top', lambda U, V, iw, ih: lime(U, V, iw, ih, base='#c9bea4', seed=9))
A.paint('ring', p_ring)
A.paint('step', p_step)
A.paint('step_top', lambda U, V, iw, ih: lime(U, V, iw, ih, base='#d6cbb1', seed=10))
A.paint('temple', p_temple)
A.paint('temple_door', p_temple_door)
A.paint('frieze', lambda U, V, iw, ih: lay(lime(U, V, iw, ih, base='#a5432c', seed=11), '#d9b25a', (np.modf(U * 6)[0] < 0.2) * 1.0))
A.paint('roof', lambda U, V, iw, ih: lime(U, V, iw, ih, base='#bfb39a', seed=12))
A.paint('column', p_column)
A.paint('ruin', G.p_stone('#c4b89d', '#7f7562', rows=3, cols=4, seed=13))
A.paint('ruin_top', lambda U, V, iw, ih: lime(U, V, iw, ih, base='#b9ad92', seed=14, amp=0.14))
A.paint('spare', G.p_flat('#808080', 0.0, 15))

B = G.Builder()
P = 'solid'

AL = 5.5                         # half-width of the alley
WT = 5.0                         # wall thickness
WH = 6.5                         # wall height
WL = 28.5                        # wall length (y)
WX = AL + WT / 2                 # wall centre x

for sx in (-1, 1):
    inner = 'w' if sx > 0 else 'e'
    outer = 'e' if sx > 0 else 'w'
    side = {inner: 'wall_in', outer: 'wall_out', 'n': 'wall_end', 's': 'wall_end'}
    S.frustum(B, A, P, sx * WX, 0.0, (WT, WL), (WT - 0.3, WL - 0.3), 0.0, WH, side, 'wall_top', under=None, base=G.BASE)
    # the sloping bench at the inner foot
    xb = sx * (AL - 0.0)
    B.poly(P, np.array([[xb - sx * 1.6, -WL / 2 + 0.4, 0.0], [xb - sx * 1.6, WL / 2 - 0.4, 0.0], [xb, WL / 2 - 0.4, 1.6], [xb, -WL / 2 + 0.4, 1.6]]),
           G.quad_uv(A.uv('bench')), out=(-sx, 0, 1), local=False)
    for yy in (-WL / 2 + 0.4, WL / 2 - 0.4):
        B.poly(P, np.array([[xb - sx * 1.6, yy, 0.0], [xb, yy, 0.0], [xb, yy, 1.6]]), G.rect_uv(A.uv('bench'), [0, 1, 1], [1, 1, 0]),
               out=(0, 1 if yy > 0 else -1, 0), local=False)
    B.poly(P, np.array([[xb - sx * 1.6, -WL / 2 + 0.4, 0.0], [xb - sx * 1.6, WL / 2 - 0.4, 0.0], [xb - sx * 1.6, WL / 2 - 0.4, -3.0],
                        [xb - sx * 1.6, -WL / 2 + 0.4, -3.0]]), G.quad_uv(A.uv('bench')), out=(-sx, 0, 0), local=False)
    # the stone ring high on the inner face, in the plane of the wall (x = const)
    xr, zr, rr = sx * (AL - 0.35), WH - 1.6, 0.9
    seg = 8
    for k in range(seg):
        a, b = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        SB.rail(B, A, P, (xr, rr * math.cos(a), zr + rr * math.sin(a)), (xr, rr * math.cos(b), zr + rr * math.sin(b)), 0.22, 'ring')

# ---- the Upper Temple of the Jaguar on the south end of the east wall (front facing the court, -x)
TX, TY = WX + 0.4, -WL / 2 + 4.0
z = WH
for k, (w, d) in enumerate(((6.8, 7.6), (5.8, 6.6))):
    S.frustum(B, A, P, TX, TY, (w, d), (w - 0.5, d - 0.5), z, z + 1.1, 'step', 'step_top', faces='nsewt')
    z += 1.1
S.frustum(B, A, P, TX, TY, (4.6, 5.4), (4.4, 5.2), z, z + 3.6, {'w': 'temple_door', 'e': 'temple', 'n': 'temple', 's': 'temple'}, None, faces='nsew')
S.frustum(B, A, P, TX, TY, (5.0, 5.8), (4.6, 5.4), z + 3.6, z + 4.3, 'frieze', 'roof', faces='nsewt')
# the outer stair down the east side of the wall to the Lower Temple
B.poly(P, np.array([[WX + WT / 2, TY - 1.6, WH], [WX + WT / 2, TY + 1.6, WH], [WX + WT / 2 + 4.0, TY + 1.6, 0.0], [WX + WT / 2 + 4.0, TY - 1.6, 0.0]]),
       G.quad_uv(A.uv('step')), out=(1, 0, 1), local=False)
for sy in (-1, 1):
    B.poly(P, np.array([[WX + WT / 2, TY + sy * 1.6, WH], [WX + WT / 2 + 4.0, TY + sy * 1.6, 0.0], [WX + WT / 2 + 4.0, TY + sy * 1.6, -3.0],
                        [WX + WT / 2, TY + sy * 1.6, -3.0]]), G.quad_uv(A.uv('wall_out')), out=(0, sy, 0), local=False)

# ---- North Temple (small) and South Temple (larger, ruined)
NY = WL / 2 + 8.5
S.frustum(B, A, P, 0.0, NY, (9.0, 6.0), (8.4, 5.4), 0.0, 2.2, 'step', 'step_top', under='ruin', base=G.BASE)
S.frustum(B, A, P, 0.0, NY + 0.6, (6.0, 3.8), (5.8, 3.6), 2.2, 5.6, {'s': 'temple_door', 'n': 'temple', 'e': 'temple', 'w': 'temple'}, None, faces='nsew')
S.frustum(B, A, P, 0.0, NY + 0.6, (6.4, 4.2), (6.0, 3.8), 5.6, 6.3, 'frieze', 'roof', faces='nsewt')
SY = -WL / 2 - 9.0
S.frustum(B, A, P, 0.0, SY, (17.0, 7.0), (16.0, 6.2), 0.0, 3.0, 'ruin', 'ruin_top', under='ruin', base=G.BASE)
for k in range(6):
    x = -6.5 + 2.6 * k
    SB.tapered(B, A, P, x, SY - 1.4, 0.55, 0.5, 3.0, 3.0 + (2.8, 4.2, 1.6, 4.4, 2.2, 3.6)[k], 'column', seg=6, cap='ruin_top')
S.frustum(B, A, P, 0.0, SY + 1.8, (14.0, 2.0), (13.6, 1.8), 3.0, 4.6, 'ruin', 'ruin_top', faces='nsewt')


# ------------------------------------------------------------------------------------------------ ground sheet
def ground(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.5, 3, 121).reshape(X.shape)
    big = tk.fbm(P3, 1 / 7.0, 2, 122).reshape(X.shape)
    rgb = G.mix_rgb(C('#a69a7c'), C('#bdb193'), np.clip(big * 1.4 - 0.2, 0, 1)) * (0.88 + 0.22 * nz)[..., None]
    alley = S.rect_outside(X, Y, AL - 1.2, WL / 2 + 1.0)
    a = 0.55 * tk.smoothstep(1.5, -0.5, alley + 1.5 * (big - 0.5))
    return rgb, a


def outline(X, Y):
    return tk.smoothstep(4.0, 0.0, S.rect_outside(X, Y, WX + WT / 2, WL / 2 + 13.0))


S.decal(B, A, 'decal', 27.0, solids=(P,), ground=ground, mask=outline, shade=0.45, ao_k=0.4, z=2.5, n=8)

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_GREAT_BALL_COURT',
    'art_define': 'ART_DEF_BUILDING_HZ_GREAT_BALL_COURT',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 0.9,
    'facing': ('the court runs north-south (y); the Upper Temple of the Jaguar stands on the east wall at its south end '
               'and faces the court (west); North Temple at +y, ruined South Temple at -y.'),
}
NOTES = ('Great Ball Court: two walls 5.5 x 28.5 x 6.5 with sloping benches and stone rings, alley 11 wide; Upper '
         'Temple of the Jaguar (two steps + temple to about 13); North Temple; ruined South Temple with column stumps; '
         'soft shadow sheet in the alley at z 2.5.')

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('stonehenge', 'great_pyramid', 'angkor_wat'))
