# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II probe - Pantheon of Rome (BUILDING_HZ_PANTHEON), city lot LSYSTEM_3x3.

At 0.55 units per metre (sources and arithmetic in staging\\VK\\_work\\notes_VK.md), the building runs 41.4 units
from the portico's steps to the back of the rotunda - three quarters of the 54-unit lot, as the stock wonders fill
theirs:
* the rotunda: 43.3 m inside + two 6.4 m walls = 56 m outside -> radius 15.4; the warm brick drum (three zones
  between cornices) to 14.3 units (26 m), five stepped rings (the real dome shows seven) and the shallow lead-grey
  saucer dome to 23.9 (43.5 m) with the open oculus (9 m ring -> radius 2.5);
* the intermediate block with the second, higher pediment, as wide as the portico;
* the portico facing -y (the front): eight grey granite columns in front (shaft + capital 14.2 m -> 7.8 units) and two
  rows of two at each side behind them, the entablature, the low pediment (white marble), the lead roof, the dark
  bronze doors in the back wall, a podium with steps;
* a soft paved forecourt and the contact shadow as one blended sheet (z 2.5). NO ground plate.

    python scenes\\hz_wm_pantheon.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
from _r12_skyline_common import G, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask, h1  # noqa: E402

NAME = 'hz_wm_pantheon'
LSYS = 'LSYSTEM_3x3'
BRICK = '#b88b60'
LEAD = '#7b828a'
MARBLE = '#e2dccd'
ROOF = '#a3a6a5'                 # the portico roofs: lighter than the dome so that the two masses separate

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.add('drum', 128, 0, 128, 64, pad=2)
A.grid(['steps_ring', 'steps_top', 'dome', 'oculus', 'block', 'pediment', 'entab', 'roof'], 128, 64, 4, 32)
A.grid(['column', 'portico_back', 'podium', 'podium_top', 'under', 'cornice', 'portico_ceiling', 'block_side'], 0, 128, 8, 32)
A.grid(['spare1', 'spare2', 'spare3', 'spare4', 'spare5', 'spare6', 'spare7', 'spare8'], 0, 160, 8, 32)


def p_drum(U, V, iw, ih):
    """The rotunda's outside (v 0 = top, u once around): warm brick, three zones between two cornice lines, a row of
    blind relieving arches in the top zone, darker footing; the lower zones with faint blind niches."""
    nz = noise_img(U, V, iw, ih, 0.25, 1)
    col = fill(U, BRICK) * (0.9 + 0.16 * nz)[..., None]
    col *= (1 - 0.07 * (np.modf(V * 40)[0] > 0.8))[..., None]                   # brick courses
    for vc in (0.30, 0.62):
        col = lay(col, '#d9ccb2', np.abs(V - vc) < 0.022)
        col = lay(col, '#6f5539', (V > vc + 0.022) & (V < vc + 0.04))
    ph = np.modf(U * 16)[0]
    arch = (np.hypot((ph - 0.5) * 2.3, (V - 0.17) * 6) < 1) & (V > 0.06)
    col = lay(col, '#8e6a48', arch * 0.75)
    niche = (np.abs(np.modf(U * 8)[0] - 0.5) < 0.12) & (V > 0.40) & (V < 0.56)
    col = lay(col, '#9a7552', niche * 0.6)
    col = lay(col, '#e2d7c0', V < 0.025)
    return lay(col, '#7a5d40', V > 0.93)


def p_steps(U, V, iw, ih):
    col = fill(U, '#cdc8bd') * (0.92 + 0.12 * noise_img(U, V, iw, ih, 0.3, 2))[..., None]
    return lay(col, '#9d998f', V > 0.8)


def p_dome(U, V, iw, ih):
    """Lead sheets (v 0 at the oculus, 1 at the foot): grey with seams running up the dome and a faint patina."""
    col = fill(U, LEAD) * (0.9 + 0.16 * noise_img(U, V, iw, ih, 0.3, 3))[..., None]
    col = lay(col, C(LEAD) * 0.8, (np.modf(U * 40)[0] < 0.12) * 0.7)
    return lay(col, '#8f979d', (V < 0.08) * 0.6)


def p_oculus(U, V, iw, ih):
    r = np.hypot(U - 0.5, V - 0.5)
    col = fill(U, '#1e1c1a')
    return lay(col, '#b9b2a4', r > 0.42)


def p_column(U, V, iw, ih):
    """A column (v 0 = top): grey granite shaft, white marble Corinthian capital and base."""
    col = fill(U, '#9a978f') * (0.92 + 0.12 * noise_img(U, V, iw, ih, 0.4, 4))[..., None]
    col = lay(col, '#f0ebdf', V < 0.16)
    col = lay(col, '#c9c2b2', (V >= 0.16) & (V < 0.19))
    return lay(col, '#e8e2d4', V > 0.93)


def p_entab(U, V, iw, ih):
    """The entablature (v 0 = top): cornice, frieze with the inscription line, architrave."""
    col = fill(U, MARBLE) * (0.94 + 0.08 * noise_img(U, V, iw, ih, 0.3, 5))[..., None]
    col = lay(col, '#b9b2a2', np.abs(V - 0.25) < 0.04)
    ins = (np.abs(V - 0.5) < 0.09) & (np.abs(U - 0.5) < 0.38) & (np.modf(U * 60)[0] < 0.55)
    col = lay(col, '#6d665a', ins * 0.8)
    return lay(col, '#c8c1b1', np.abs(V - 0.72) < 0.03)


def p_pediment(U, V, iw, ih):
    """The pediment's triangle (v 0 = apex): plain marble tympanum (its bronze relief is lost) inside a raking
    cornice."""
    col = fill(U, MARBLE) * (0.95 + 0.07 * noise_img(U, V, iw, ih, 0.3, 6))[..., None]
    edge = (np.abs(V - np.abs(U - 0.5) * 2) < 0.08) | (V > 0.88)
    return lay(col, '#f4efe4', edge)


def p_back(U, V, iw, ih):
    """The portico's back wall (v 0 = top): shade, the two great niches and the tall bronze doors."""
    col = fill(U, '#5a5248') * (0.92 + 0.1 * noise_img(U, V, iw, ih, 0.3, 7))[..., None]
    col = lay(col, '#2c2620', box_mask(U, V, 0.40, 0.60, 0.30, 1.0))
    col = lay(col, '#6c5a3a', box_mask(U, V, 0.42, 0.58, 0.34, 1.0))
    for uc in (0.16, 0.84):
        col = lay(col, '#3e3830', box_mask(U, V, uc - 0.07, uc + 0.07, 0.35, 0.85))
    return col


def p_roof(U, V, iw, ih):
    col = fill(U, ROOF) * (0.93 + 0.1 * noise_img(U, V, iw, ih, 0.3, 8))[..., None]
    return lay(col, C(ROOF) * 0.82, (np.modf(U * 14)[0] < 0.1) * 0.8)


def p_block(U, V, iw, ih):
    col = fill(U, '#c19a72') * (0.9 + 0.14 * noise_img(U, V, iw, ih, 0.3, 9))[..., None]
    col = lay(col, '#d9ccb2', np.abs(V - 0.30) < 0.03)
    col = lay(col, '#e2d7c0', V < 0.05)
    return lay(col, '#7a5d40', V > 0.93)


A.paint('drum', p_drum)
A.paint('steps_ring', p_steps)
A.paint('steps_top', G.p_flat('#d8d4ca', 0.05, 10))
A.paint('dome', p_dome)
A.paint('oculus', p_oculus)
A.paint('block', p_block)
A.paint('block_side', p_block)
A.paint('pediment', p_pediment)
A.paint('entab', p_entab)
A.paint('roof', p_roof)
A.paint('column', p_column)
A.paint('portico_back', p_back)
A.paint('podium', G.p_stone('#c9c1b0', '#9a9282', rows=3, cols=6, seed=11))
A.paint('podium_top', G.p_flat('#d4cdbd', 0.05, 12))
A.paint('under', G.p_flat('#6e6458', 0.05, 13))
A.paint('cornice', G.p_flat('#e0d6c0', 0.05, 14))
A.paint('portico_ceiling', G.p_flat('#4a443c', 0.05, 15))
for k in range(1, 9):
    A.paint('spare%d' % k, G.p_flat('#808080', 0.0, 20 + k))

B = G.Builder()
P = 'solid'
K = 0.55                                    # units per metre

# ------------------------------------------------------------------------------------------------ rotunda
RX, RY = 0.0, 5.0
R_OUT = 15.4
Z_DRUM = 14.3
SEG = 20
S.ring_band(B, A, P, RX, RY, R_OUT + 0.25, R_OUT, G.BASE, -1.0, 'under', seg=SEG)
S.ring_band(B, A, P, RX, RY, R_OUT, R_OUT, -1.0, Z_DRUM, 'drum', seg=SEG, u_rep=1.0)
# the crowning cornice of the drum
S.ring_band(B, A, P, RX, RY, R_OUT + 0.45, R_OUT + 0.45, Z_DRUM - 0.1, Z_DRUM + 0.55, 'cornice', seg=SEG)
S.annulus(B, A, P, RX, RY, R_OUT - 0.4, R_OUT + 0.45, Z_DRUM + 0.55, 'steps_top', seg=SEG)
# five step rings
z = Z_DRUM + 0.55
r = R_OUT - 0.4
RING_H, RING_IN = 0.85, 0.62
for k in range(5):
    S.ring_band(B, A, P, RX, RY, r, r, z, z + RING_H, 'steps_ring', seg=SEG)
    S.annulus(B, A, P, RX, RY, r - RING_IN, r, z + RING_H, 'steps_top', seg=SEG)
    z += RING_H
    r -= RING_IN
# the saucer dome with the open oculus
Z_TOP = 43.5 * K
rim = S.cap_dome(B, A, P, RX, RY, r + 0.05, z, Z_TOP, 2.5, 'dome', seg=SEG, rings=4)
S.ring_band(B, A, P, RX, RY, 2.5, 2.5, rim, rim + 0.35, 'cornice', seg=12)
S.annulus(B, A, P, RX, RY, 2.0, 2.5, rim + 0.35, 'cornice', seg=12)
S.disc_poly(B, A, P, RX, RY, 2.05, rim - 0.4, 'oculus', seg=12)

# ------------------------------------------------------------------------------------------------ block + portico
HW = 9.1                                    # half width of portico and block (33.1 m)
Y_F = -20.7                                 # portico front (column line - 0.7)
Y_B = -12.2                                 # portico back = block front
Y_BB = -6.0                                 # block back (inside the drum)
Z_POD = 0.8                                 # podium top (the seven steps, 1.3 m)
Z_COL = Z_POD + 14.2 * K                    # 8.6: column tops
Z_ENT = Z_COL + 1.6                         # 10.2: entablature top
PED = math.tan(math.radians(23.0))

# intermediate block, to the drum's height, with its own (higher) pediment and a gabled roof running into the drum
S.frustum(B, A, P, 0.0, (Y_B + Y_BB) / 2, (2 * HW + 0.6, Y_BB - Y_B), (2 * HW + 0.6, Y_BB - Y_B), G.ZB, Z_DRUM,
          {'s': 'portico_back', 'e': 'block_side', 'w': 'block_side', 'n': 'block'}, None, under='under', faces='sew')
S.frustum(B, A, P, 0.0, (Y_B + Y_BB) / 2, (2 * HW + 0.6, Y_BB - Y_B), (2 * HW + 0.6, Y_BB - Y_B), G.BASE, G.ZB, 'under', None, faces='sew')
S.frustum(B, A, P, 0.0, (Y_B + Y_BB) / 2, (2 * HW + 1.2, Y_BB - Y_B + 0.6), (2 * HW + 1.2, Y_BB - Y_B + 0.6), Z_DRUM - 0.1, Z_DRUM + 0.55, 'cornice', 'steps_top', faces='nsewt')


def gable(y0, y1, hw, z0, cell_face, cell_roof, back=True):
    """A gabled roof over x in [-hw, hw] from y0 (front, -y) to y1: the triangular pediment face at y0, two roof
    slopes, the back triangle at y1 if back."""
    zt = z0 + hw * PED
    tri = np.array([[-hw, y0, z0], [hw, y0, z0], [0.0, y0, zt]])
    B.poly(P, tri, G.rect_uv(A.uv(cell_face), [0, 1, 0.5], [1, 1, 0]), out=(0, -1, 0), local=False)
    if back:
        tri = np.array([[hw, y1, z0], [-hw, y1, z0], [0.0, y1, zt]])
        B.poly(P, tri, G.rect_uv(A.uv(cell_face), [0, 1, 0.5], [1, 1, 0]), out=(0, 1, 0), local=False)
    o = 0.35
    for sx in (-1, 1):
        pts = np.array([[sx * (hw + o), y0 - o, z0 - o * PED], [sx * (hw + o), y1, z0 - o * PED], [0.0, y1, zt + 0.05], [0.0, y0 - o, zt + 0.05]])
        B.poly(P, pts, G.quad_uv(A.uv(cell_roof)), out=(sx, 0, 1.5), local=False)
    return zt


gable(Y_B - 0.3, Y_BB + 2.0, HW + 0.6, Z_DRUM + 0.55, 'pediment', 'roof', back=False)

# podium with the front steps (sides run into the ground)
S.frustum(B, A, P, 0.0, (Y_F - 1.6 + Y_B) / 2, (2 * HW + 1.4, Y_B - Y_F + 1.6), (2 * HW + 1.0, Y_B - Y_F + 1.2), 0.0, Z_POD,
          'podium', 'podium_top', under='under', base=G.BASE)
# columns: eight in front, two rows of two at each side behind them
XS = [-HW + 0.8 + i * (2 * HW - 1.6) / 7.0 for i in range(8)]
YC = Y_F + 0.9
for x in XS:
    S.prism(B, A, P, x, YC, 0.46, Z_POD, Z_COL, 'column', seg=6)
for x in (XS[0], XS[1], XS[6], XS[7]):
    for y in (YC + 2.7, YC + 5.4):
        S.prism(B, A, P, x, y, 0.46, Z_POD, Z_COL, 'column', seg=6)
# the shaded ceiling under the portico roof (seen from low corners) and the entablature box
S.frustum(B, A, P, 0.0, (Y_F + Y_B) / 2, (2 * HW, Y_B - Y_F), (2 * HW, Y_B - Y_F), Z_COL, Z_ENT, 'entab', 'roof', faces='sewn')
pts = np.array([[-HW, Y_F, Z_COL], [-HW, Y_B, Z_COL], [HW, Y_B, Z_COL], [HW, Y_F, Z_COL]])
B.poly(P, pts, G.quad_uv(A.uv('portico_ceiling')), out=(0, 0, -1), local=False)
zt = gable(Y_F - 0.1, Y_B, HW + 0.2, Z_ENT, 'pediment', 'roof', back=False)


# ------------------------------------------------------------------------------------------------ ground sheet
def ground(X, Y):
    """A paved forecourt before the portico (grey-beige setts), fading out."""
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.0, 3, 51).reshape(X.shape)
    rgb = G.C('#a59d8e') * (0.85 + 0.22 * nz)[..., None]
    sett = (np.modf(X / 1.4)[0] < 0.1) | (np.modf(Y / 1.4)[0] < 0.1)
    rgb = np.where(sett[..., None], rgb * 0.85, rgb)
    big = tk.fbm(P3, 1 / 7.0, 2, 52).reshape(X.shape)
    d = np.hypot(X / 13.0, (Y + 24.0) / 7.0) + 0.35 * (big - 0.5)
    a = 0.75 * tk.smoothstep(1.0, 0.6, d)
    return rgb, a


def outline(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    wob = (tk.fbm(P3, 1 / 6.0, 2, 53).reshape(X.shape) - 0.5) * 4.0
    rot = tk.smoothstep(21.0, 16.0, np.hypot(X - RX, Y - RY) + wob)
    por = tk.smoothstep(6.0, 1.0, S.rect_outside(X, Y + 16.0, HW + 1.0, 7.0) + wob)
    return np.maximum(rot, por)


S.decal(B, A, 'decal', 27.0, solids=(P,), ground=ground, mask=outline, shade=0.5, ao_k=0.4, z=2.5, n=8)

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_PANTHEON',
    'art_define': 'ART_DEF_BUILDING_HZ_PANTHEON',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.0,
    'facing': ('front = south (-y): the portico with its eight columns and pediment faces -y; the rotunda is north of '
               'it. The round drum and dome read from every side; the city layout may turn the lot so that the portico '
               'faces any of the four diagonals of the screen.'),
}
NOTES = ('Pantheon: rotunda r %.1f, drum to %.1f, five step rings, saucer dome to %.1f with oculus r 2.5; block with '
         'the second pediment; portico %.1f wide, 8 + 4 columns to %.1f, pediment apex %.1f; podium 0.8; paved forecourt + '
         'shadow sheet at z 2.5.' % (R_OUT, Z_DRUM, Z_TOP, 2 * HW, Z_COL, zt))

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('hagia_sophia', 'taj_mahal', 'stonehenge'))
