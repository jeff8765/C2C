# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VK) - Valley of the Temples (BUILDING_HZ_VALLEY_OF_THE_TEMPLES),
LSYSTEM_3x3 (the candidate list proposed 3x2; decision 20 allows only 2x2 / 3x3).

Agrigento's best-preserved temple stands for the valley: the Temple of Concordia (Wikipedia "Temple of Concordia,
Agrigento": "the largest and best-preserved Doric temple in Sicily"; "The well-preserved peristasis of six by thirteen
columns stands on a crepidoma of four steps (measuring 39.42 m x 16.92 m ...)"; "The cella measures 28.36 m x 9.4 m";
"The columns are 6 m high and carved with twenty flutes"). At 1.1 units per metre: crepidoma 43.4 x 18.6 in four
steps, 6 x 13 golden calcarenite columns 7.4 high (the 6 m shafts + capitals), the entablature ring, both pediments
(they survive) and the roofless cella inside, as the temple stands today; three small olive trees. The crepidoma's
sides run on down in the same stone.

    python scenes\\hz_wm_valley_of_the_temples.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
from _r12_skyline_common import G, E, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask  # noqa: E402

NAME = 'hz_wm_valley_of_the_temples'
LSYS = 'LSYSTEM_3x3'
GOLD = '#d1a868'
K = 1.1

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['step', 'step_top', 'column', 'entab', 'entab_in', 'entab_top', 'pediment', 'cella',
        'cella_top', 'crown', 'trunk', 'spare1', 'spare2', 'spare3', 'spare4', 'spare5'], 128, 0, 4, 32)


def stone(base, seed, amp=0.08):
    def f(U, V, iw, ih):
        return fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]
    return f


def p_column(U, V, iw, ih):
    """A Doric column (v 0 = top): echinus + abacus as a lighter band, fluted shaft (dark flutes), weathered foot."""
    col = stone(GOLD, 1)(U, V, iw, ih)
    col = lay(col, C(GOLD) * 0.78, (np.modf(U * 20)[0] < 0.3) * 0.6)
    col = lay(col, '#e0bd84', V < 0.10)
    col = lay(col, C(GOLD) * 0.7, (V > 0.10) & (V < 0.13))
    return col * (1 - 0.15 * V)[..., None]


def p_entab(U, V, iw, ih):
    """Entablature outside (v 0 = top): cornice, frieze of triglyphs (dark verticals) and metopes, architrave."""
    col = stone('#d8b173', 2)(U, V, iw, ih)
    col = lay(col, C(GOLD) * 0.8, (V > 0.18) & (V < 0.22))
    tri = (V > 0.22) & (V < 0.58) & (np.modf(U * 16)[0] < 0.25)
    col = lay(col, C(GOLD) * 0.62, tri * 0.9)
    return lay(col, C(GOLD) * 0.8, (V > 0.58) & (V < 0.61))


def p_ped(U, V, iw, ih):
    col = stone('#d6ae70', 3)(U, V, iw, ih)
    return lay(col, '#e4c48d', (np.abs(V - np.abs(U - 0.5) * 2) < 0.08) | (V > 0.9))


A.paint('step', G.p_stone('#c79d5e', '#9b7744', rows=2, cols=8, seed=4))
A.paint('step_top', stone('#d9b67c', 5))
A.paint('column', p_column)
A.paint('entab', p_entab)
A.paint('entab_in', stone('#b28a52', 6))
A.paint('entab_top', stone('#c9a265', 7))
A.paint('pediment', p_ped)
A.paint('cella', G.p_stone('#c99f62', '#a07a47', rows=6, cols=5, seed=8))
A.paint('cella_top', stone('#c19858', 9))
A.paint('crown', G.p_foliage('#6f7f4a', 10, light=0.25))
A.paint('trunk', G.p_flat('#5a4a38', 0.08, 11))
for k in range(1, 6):
    A.paint('spare%d' % k, G.p_flat('#808080', 0.0, 20 + k))

B = G.Builder()
P = 'solid'
TX, TY = 0.0, 2.0
L, W = 39.42 * K, 16.92 * K                   # crepidoma (bottom step)
STEP_H, STEP_IN = 0.45, 0.45
# crepidoma: four steps, the lowest running on down in the same stone
z = 0.0
l, w = L, W
for k in range(4):
    S.frustum(B, A, P, TX, TY, (w, l), (w, l), z, z + STEP_H, 'step', 'step_top', under='step', base=(G.BASE if k == 0 else None))
    z += STEP_H
    l, w = l - 2 * STEP_IN, w - 2 * STEP_IN
ZS = z                                         # stylobate
# the peristasis: 6 x 13 columns on the stylobate
CL, CW = l - 1.6, w - 1.6
ZC = ZS + 6.7 * K                              # top of the capitals
RC = 0.62 * K
xs = [TX - CW / 2 + i * CW / 5.0 for i in range(6)]
ys = [TY - CL / 2 + j * CL / 12.0 for j in range(13)]
pos = set()
for x in xs:
    pos.add((round(x, 3), round(ys[0], 3)))
    pos.add((round(x, 3), round(ys[-1], 3)))
for y in ys:
    pos.add((round(xs[0], 3), round(y, 3)))
    pos.add((round(xs[-1], 3), round(y, 3)))
for (x, y) in sorted(pos):
    S.prism(B, A, P, x, y, RC, ZS, ZC, 'column', seg=6)
# the entablature ring (outer faces carry the frieze, inner faces plain), open in the middle (roofless)
ZE = ZC + 2.9 * K
ow, ol = CW + 2 * RC + 0.6, CL + 2 * RC + 0.6
t = 2.0
for (cx, cy, sx, sy, outs) in ((TX, TY - ol / 2 + t / 2, ow, t, 's'), (TX, TY + ol / 2 - t / 2, ow, t, 'n'),
                               (TX - ow / 2 + t / 2, TY, t, ol - 2 * t, 'w'), (TX + ow / 2 - t / 2, TY, t, ol - 2 * t, 'e')):
    side = {'s': 'entab_in', 'n': 'entab_in', 'e': 'entab_in', 'w': 'entab_in'}
    side[outs] = 'entab'
    S.frustum(B, A, P, cx, cy, (sx, sy), (sx, sy), ZC, ZE, side, 'entab_top')
    pts = np.array([[cx - sx / 2, cy - sy / 2, ZC], [cx - sx / 2, cy + sy / 2, ZC], [cx + sx / 2, cy + sy / 2, ZC], [cx + sx / 2, cy - sy / 2, ZC]])
    B.poly(P, pts, G.quad_uv(A.uv('entab_in')), out=(0, 0, -1), local=False)
# the two pediments (solid triangles, raking cornice on top)
PED = math.tan(math.radians(13.0))
zt = ZE + ow / 2 * PED
for (y0, y1, o) in ((TY - ol / 2, TY - ol / 2 + 1.2, -1), (TY + ol / 2, TY + ol / 2 - 1.2, 1)):
    for yy, oo in ((y0, o), (y1, -o)):
        tri = np.array([[TX - ow / 2, yy, ZE], [TX + ow / 2, yy, ZE], [TX, yy, zt]])
        B.poly(P, tri, G.rect_uv(A.uv('pediment'), [0, 1, 0.5], [1, 1, 0]), out=(0, oo, 0), local=False)
    for sx in (-1, 1):
        pts = np.array([[TX + sx * (ow / 2 + 0.2), min(y0, y1) - 0.2, ZE - 0.05], [TX + sx * (ow / 2 + 0.2), max(y0, y1) + 0.2, ZE - 0.05],
                        [TX, max(y0, y1) + 0.2, zt + 0.25], [TX, min(y0, y1) - 0.2, zt + 0.25]])
        B.poly(P, pts, G.quad_uv(A.uv('entab_top')), out=(sx, 0, 3), local=False)
# the roofless cella inside: four walls to the capitals' height
CEL, CEW = 28.36 * K, 9.4 * K
for (cx, cy, sx, sy) in ((TX, TY - CEL / 2, CEW, 1.0), (TX, TY + CEL / 2, CEW, 1.0), (TX - CEW / 2, TY, 1.0, CEL), (TX + CEW / 2, TY, 1.0, CEL)):
    S.frustum(B, A, P, cx, cy, (sx, sy), (sx, sy), ZS, ZC - 0.4, 'cella', 'cella_top')
# three small olive trees
for i, (x, y, h) in enumerate(((-15.0, -16.0, 6.5), (16.0, -12.0, 5.5), (-16.5, 17.0, 6.0))):
    G.round_tree(B, A, x, y, h, 2.6, 'crown', 'trunk', part=P, seed=i, seg=7, rings=3, squash=0.75)


def outline(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    wob = (tk.fbm(P3, 1 / 5.0, 2, 41).reshape(X.shape) - 0.5) * 3.0
    return tk.smoothstep(4.0, 0.5, S.rect_outside(X - TX, Y - TY, W / 2, L / 2) + wob)


S.decal(B, A, 'decal', 27.0, solids=(P,), ground=None, mask=outline, shade=0.5, ao_k=0.35, z=2.5, n=8)

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_VALLEY_OF_THE_TEMPLES',
    'art_define': 'ART_DEF_BUILDING_HZ_VALLEY_OF_THE_TEMPLES',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.0,
    'facing': ('the temple runs north-south (long axis y); its pediment ends face -y and +y (the real temple faces east; '
               'the city layout turns it anyway).'),
}
NOTES = ('Valley of the Temples (Temple of Concordia): crepidoma 43.4 x 18.6 in four steps, 6 x 13 golden Doric columns '
         'to %.1f, entablature ring to %.1f, both pediments to %.1f, roofless cella; three olive trees.' % (ZC, ZE, zt))

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('stonehenge', 'taj_mahal', 'kremlin'))
