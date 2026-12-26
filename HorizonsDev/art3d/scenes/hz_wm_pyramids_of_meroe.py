# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VL, r12-model-b) - Pyramids of Meroe (BUILDING_HZ_PYRAMIDS_OF_MEROE),
lot LSYSTEM_3x3 (54 x 54 world units).

The royal cemetery of Kush at Begarawiya (en.wikipedia.org "Pyramids of Meroe", staging\\VL\\_work\\refs\\
wp_Pyramids_of_Meroe.txt): pyramids of local sandstone "under 30 metres in height", "distinguished by their steep
angle of 72 degrees", "most were not faced smooth but stepped, and they apparently had no pointed apex; instead,
they were slightly flattened at the top", "they stood on a low base"; the royal pyramids of the first group average
18 m a side; "the mortuary temples in front of the pyramids are built of sandstone ... preceded by a pylon".
Many lost their tops (commonly told of Ferlini's treasure hunt, 1834; not in the fetched page) - two of the seven
here are truncated. At 0.9 units per metre: seven pyramids of 8-16 units a side (the largest 18 m -> 16 units,
24.6 high at 72 degrees), each on a low base with its small chapel and pylon on the east (+x) side, in a loose
cluster about 42 units across. Red-brown sandstone in courses, the pylons a shade lighter. A small sand sheet
round the feet. NO ground plate; the pyramids run on down at their own slope to z = -20.

    python scenes\\hz_wm_pyramids_of_meroe.py [quick|full]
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

NAME = 'hz_wm_pyramids_of_meroe'
LSYS = 'LSYSTEM_3x3'
SAND = '#a8654a'
TAN72 = math.tan(math.radians(72.0))

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['pyr0', 'pyr1', 'pyr2', 'ruin', 'top', 'base', 'base_top', 'chapel',
        'pylon', 'pylon_e', 'roof', 'spare1', 'spare2', 'spare3', 'spare4', 'spare5'], 128, 0, 4, 32)


def stone(U, V, iw, ih, base, seed, amp=0.1):
    return fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]


def p_pyr(base, seed, rows=14):
    """A stepped pyramid face (v 0 = apex, 1 = foot): courses, each with a lit tread line and a dark riser shadow."""
    def f(U, V, iw, ih):
        col = stone(U, V, iw, ih, base, seed)
        ph = np.modf(V * rows)[0]
        col = lay(col, C(base) * 1.18, (ph < 0.16) * 1.0)
        col = lay(col, C(base) * 0.66, ((ph > 0.78)) * 1.0)
        joint = np.abs(np.modf(U * 7 + np.floor(V * rows) * 0.5)[0] - 0.5) > 0.47
        return lay(col, C(base) * 0.75, joint * 0.6)
    return f


def p_pylon(east, seed):
    """The chapel pylon face: lighter sandstone, a dark doorway in the middle (east face), a cornice at the top."""
    def f(U, V, iw, ih):
        col = stone(U, V, iw, ih, '#bd7f61', seed)
        col = lay(col, '#e0b99c', (V < 0.08) * 1.0)
        col = lay(col, '#7a4632', ((V >= 0.08) & (V < 0.13)) * 1.0)
        if east:
            col = lay(col, '#2e1a12', box_mask(U, V, 0.40, 0.60, 0.45, 1.0))
            col = lay(col, '#8f5640', box_mask(U, V, 0.12, 0.34, 0.25, 0.85) * 0.5)
            col = lay(col, '#8f5640', box_mask(U, V, 0.66, 0.88, 0.25, 0.85) * 0.5)
        return col
    return f


A.paint('pyr0', p_pyr(SAND, 1))
A.paint('pyr1', p_pyr('#9b5b42', 2))
A.paint('pyr2', p_pyr('#b06d50', 3))
A.paint('ruin', p_pyr('#a2624a', 4, rows=10))
A.paint('top', lambda U, V, iw, ih: stone(U, V, iw, ih, '#c08568', 5))
A.paint('base', G.p_stone('#8f553f', '#62392a', rows=2, cols=5, seed=6))
A.paint('base_top', lambda U, V, iw, ih: stone(U, V, iw, ih, '#b47a5c', 7))
A.paint('chapel', p_pylon(False, 8))
A.paint('pylon', p_pylon(False, 9))
A.paint('pylon_e', p_pylon(True, 10))
A.paint('roof', lambda U, V, iw, ih: stone(U, V, iw, ih, '#c48b6d', 11))
for k in range(1, 6):
    A.paint('spare%d' % k, G.p_flat('#808080', 0.0, 11 + k))

B = G.Builder()
P = 'solid'

# x, y, base side, truncated?  (east = +x; the chapels stand east of each pyramid)
PYRS = [(-4.0, 5.0, 16.0, False), (10.0, 13.0, 11.0, False), (-15.0, -5.0, 12.0, False), (4.0, -9.0, 13.0, True),
        (14.5, -1.0, 9.0, False), (-13.5, 14.0, 8.5, True), (-5.0, -18.0, 9.0, False)]
CELLS = ['pyr0', 'pyr1', 'pyr2']
tops = []
for k, (x, y, b, trunc) in enumerate(PYRS):
    ZB = 0.9                                                    # the low base
    S.frustum(B, A, P, x, y, (b + 1.6, b + 1.6), (b + 1.2, b + 1.2), 0.0, ZB, 'base', 'base_top', under='base', base=G.BASE)
    h = b / 2.0 * TAN72
    flat = b * (0.42 if trunc else 0.08)
    hh = h * (1 - flat / b)
    cell = 'ruin' if trunc else CELLS[k % 3]
    zt = SB.pyramid(B, A, P, x, y, b, hh, cell, z0=ZB, top=flat, top_cell='top', base=None)
    tops.append(zt)
    # the chapel (one or two rooms) and its pylon, on the east side
    cl, cw, chh = b * 0.42, b * 0.36, max(2.6, b * 0.22)
    S.frustum(B, A, P, x + b / 2 + cl / 2 - 0.3, y, (cl, cw), (cl - 0.2, cw - 0.2), 0.0, chh, 'chapel', 'roof', under='chapel', base=G.BASE)
    pw, pt, ph = cw * 1.9, max(1.2, b * 0.1), chh * 1.45
    S.frustum(B, A, P, x + b / 2 + cl + pt / 2 - 0.5, y, (pt, pw), (pt * 0.8, pw * 0.86), 0.0, ph,
              {'e': 'pylon_e', 'w': 'pylon', 'n': 'pylon', 's': 'pylon'}, 'roof', under='pylon', base=G.BASE)


# ------------------------------------------------------------------------------------------------ ground sheet
def ground(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.5, 3, 91).reshape(X.shape)
    big = tk.fbm(P3, 1 / 8.0, 2, 92).reshape(X.shape)
    rgb = G.mix_rgb(C('#b08a62'), C('#c9a479'), np.clip(big * 1.4 - 0.2, 0, 1)) * (0.88 + 0.22 * nz)[..., None]
    d = np.full(X.shape, 1e9)
    for (x, y, b, _t) in PYRS:
        d = np.minimum(d, S.rect_outside(X - x - b * 0.3, Y - y, b / 2 + b * 0.4, b / 2 + 0.8))
    d = d + 3.0 * (big - 0.5)
    a = 0.6 * tk.smoothstep(4.0, 0.0, d)
    return rgb, a


S.decal(B, A, 'decal', 26.0, solids=(P,), ground=ground, mask=None, shade=0.5, ao_k=0.4, z=2.5, n=8)

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_PYRAMIDS_OF_MEROE',
    'art_define': 'ART_DEF_BUILDING_HZ_PYRAMIDS_OF_MEROE',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 0.9,
    'facing': 'a cluster that reads from every side; the chapels and their pylons face east (+x).',
}
NOTES = ('Pyramids of Meroe: seven 72-degree stepped pyramids, bases 8.5-16 (largest 24 high), two truncated, each '
         'on a 0.9 base with a chapel and pylon to the east; sand sheet at z 2.5.')

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('stonehenge', 'great_pyramid', 'angkor_wat'))
