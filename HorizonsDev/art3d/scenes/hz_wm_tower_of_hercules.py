# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VL, r12-model-b) - Tower of Hercules (BUILDING_HZ_TOWER_OF_HERCULES),
lot LSYSTEM_2x2 (36 x 36 world units).

The Roman lighthouse of A Coruna (en.wikipedia.org "Tower of Hercules", staging\\VL\\_work\\refs\\
wp_Tower_of_Hercules.txt: built in the late 1st century, "the surviving 34-metre tower core was restored, including
the construction of a new 21-metre fourth storey" by Eustaquio Giannini in the 18th century; still a working
lighthouse). The square plan (about 11.4 m) and the diagonal bands of Giannini's facade, which trace the Roman ramp
that once wound round the core, are commonly given (not in the fetched page). At 0.65 units per metre:
* a low battered granite plinth (2 m) 10.4 units square;
* the square Roman core in three storeys to 34 m -> 22 units, 7.4 units square, pale grey granite, the diagonal ramp
  bands and small paired windows carried in the texture, a slight cornice at each storey;
* the 18th-century top: a balustraded terrace, the octagonal fourth stage, the glazed lantern and its dark dome,
  to 55 m -> 36 units;
* a small granite-and-turf sheet round the foot. NO ground plate; the plinth runs on down in granite.

    python scenes\\hz_wm_tower_of_hercules.py [quick|full]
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

NAME = 'hz_wm_tower_of_hercules'
LSYS = 'LSYSTEM_2x2'
GRANITE = '#c3c0b6'
M = 0.65

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['face1', 'face2', 'face3', 'cornice', 'plinth', 'plinth_top', 'terrace', 'octa',
        'lantern', 'dome', 'balus', 'spare1', 'spare2', 'spare3', 'spare4', 'spare5'], 128, 0, 4, 32)
DARK = '#2d2c2a'


def granite(U, V, iw, ih, base=GRANITE, seed=0, amp=0.08):
    return fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]


def p_face(storey, seed):
    """One storey of a face (v 0 = top): granite ashlar, two diagonal ramp bands rising left to right (continuous
    from storey to storey: the band phase shifts by storey), two small dark windows one above the other."""
    def f(U, V, iw, ih):
        col = granite(U, V, iw, ih, seed=seed)
        col *= (1 - 0.06 * (np.modf(V * 10)[0] > 0.88))[..., None]
        ph = np.modf((U - (1 - V)) * 0.5 + 0.5 * storey + 10)[0]                # bands rise to the right
        band = np.abs(ph - 0.25) < 0.085
        col = lay(col, C(GRANITE) * 0.62, band * 1.0)
        col = lay(col, C(GRANITE) * 1.12, (np.abs(ph - 0.25 - 0.075) < 0.018) * 1.0)
        for vc in (0.30, 0.68):
            col = lay(col, DARK, box_mask(U, V, 0.44, 0.56, vc - 0.07, vc + 0.07))
        return lay(col, C(GRANITE) * 0.8, V > 0.95)
    return f


def p_cornice(U, V, iw, ih):
    col = granite(U, V, iw, ih, base='#d2cfc6', seed=4)
    return lay(col, '#6f6c66', (V > 0.6) * 1.0)


def p_octa(U, V, iw, ih):
    """The octagonal 18th-century stage (u once round 8 facets): pale stone, one window per facet, dark base line."""
    col = granite(U, V, iw, ih, base='#d6d2c7', seed=5)
    ph = np.modf(U * 8)[0]
    col = lay(col, DARK, ((np.abs(ph - 0.5) < 0.16) & (V > 0.25) & (V < 0.65)) * 1.0)
    col = lay(col, '#a29e95', (np.abs(ph - 0.0) < 0.05) * 1.0)
    return lay(col, '#77736c', (V > 0.9) * 1.0)


def p_lantern(U, V, iw, ih):
    col = fill(U, '#f1e2a0')
    ph = np.modf(U * 8)[0]
    col = lay(col, '#3b3b3b', (np.abs(ph - 0.0) < 0.08) | (np.abs(ph - 1.0) < 0.08))
    return lay(col, '#3b3b3b', (V < 0.1) | (V > 0.9))


def p_balus(U, V, iw, ih):
    col = granite(U, V, iw, ih, base='#d8d4ca', seed=7)
    gap = (np.abs(np.modf(U * 10)[0] - 0.5) < 0.22) & (V > 0.25) & (V < 0.8)
    return lay(col, '#6a675f', gap * 1.0)


A.paint('face1', p_face(0, 1))
A.paint('face2', p_face(1, 2))
A.paint('face3', p_face(2, 3))
A.paint('cornice', p_cornice)
A.paint('plinth', G.p_stone('#a9a59b', '#6e6a62', rows=3, cols=4, seed=8))
A.paint('plinth_top', G.p_stone('#b8b4aa', '#87837a', rows=4, cols=4, seed=9))
A.paint('terrace', lambda U, V, iw, ih: granite(U, V, iw, ih, base='#a8a59d', seed=10))
A.paint('octa', p_octa)
A.paint('lantern', p_lantern)
A.paint('dome', lambda U, V, iw, ih: granite(U, V, iw, ih, base='#3e4447', seed=11, amp=0.1))
A.paint('balus', p_balus)
for k in range(1, 6):
    A.paint('spare%d' % k, G.p_flat('#808080', 0.0, 11 + k))

B = G.Builder()
P = 'solid'

# ---- plinth (2 m), runs on down in the same masonry
ZP = 2.0 * M
S.frustum(B, A, P, 0.0, 0.0, (10.4, 10.4), (9.6, 9.6), 0.0, ZP, 'plinth', 'plinth_top', under='plinth', base=G.BASE)
# ---- the square core: three storeys to 34 m
W = 11.4 * M
Z1 = 34.0 * M
zs = np.linspace(ZP, Z1, 4)
for k in range(3):
    S.frustum(B, A, P, 0.0, 0.0, (W, W), (W - 0.12, W - 0.12), zs[k], zs[k + 1], ('face1', 'face2', 'face3')[k], None, faces='nsew')
    if k:
        S.frustum(B, A, P, 0.0, 0.0, (W + 0.45, W + 0.45), (W + 0.45, W + 0.45), zs[k] - 0.3, zs[k] + 0.25, 'cornice', 'terrace')
S.frustum(B, A, P, 0.0, 0.0, (W + 0.7, W + 0.7), (W + 0.7, W + 0.7), Z1 - 0.2, Z1 + 0.45, 'cornice', 'terrace')
# ---- terrace balustrade (a low parapet) round the top
ZT = Z1 + 0.45
for side, (p0, p1, out) in {'s': ((-1, -1), (1, -1), (0, -1, 0)), 'e': ((1, -1), (1, 1), (1, 0, 0)),
                            'n': ((1, 1), (-1, 1), (0, 1, 0)), 'w': ((-1, 1), (-1, -1), (-1, 0, 0))}.items():
    h = (W + 0.5) / 2
    G.wall(B, A, P, np.array(p0) * h, np.array(p1) * h, ZT, ZT + 0.9, 'balus', out, base=ZT)
# ---- octagonal fourth stage, lantern, dome (to 55 m)
Z2 = 49.0 * M
SB.tapered(B, A, P, 0.0, 0.0, 2.95, 2.75, ZT, Z2, 'octa', seg=8, rot=22.5)
S.frustum(B, A, P, 0.0, 0.0, (6.6, 6.6), (6.6, 6.6), Z2, Z2 + 0.45, 'cornice', 'terrace')
SB.tapered(B, A, P, 0.0, 0.0, 1.9, 1.9, Z2 + 0.45, 53.0 * M, 'lantern', seg=8, rot=22.5)
S.cap_dome(B, A, P, 0.0, 0.0, 2.25, 53.0 * M, 55.5 * M, 0.0001, 'dome', seg=8, rings=3)
SB.rail(B, A, P, (0, 0, 55.4 * M), (0, 0, 55.4 * M + 1.4), 0.12, 'dome')


# ------------------------------------------------------------------------------------------------ ground sheet
def ground(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.0, 3, 81).reshape(X.shape)
    big = tk.fbm(P3, 1 / 5.0, 2, 82).reshape(X.shape)
    rgb = G.mix_rgb(C('#7c7a6c'), C('#9a978a'), np.clip(big * 1.4 - 0.2, 0, 1)) * (0.85 + 0.25 * nz)[..., None]
    d = S.rect_outside(X, Y, 5.2, 5.2) + 2.5 * (big - 0.5)
    a = 0.65 * tk.smoothstep(4.0, 0.0, d) * tk.smoothstep(-0.4, 0.4, S.rect_outside(X, Y, 5.2, 5.2))
    return rgb, a


S.decal(B, A, 'decal', 14.0, solids=(P,), ground=ground, mask=lambda X, Y: tk.smoothstep(13.5, 7.0, np.hypot(X, Y)), shade=0.5, ao_k=0.4, z=2.5, n=6)

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_TOWER_OF_HERCULES',
    'art_define': 'ART_DEF_BUILDING_HZ_TOWER_OF_HERCULES',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.2,
    'facing': 'square tower, the same on all four faces (the ramp bands rise to the right on every face).',
}
NOTES = ('Tower of Hercules: plinth 10.4 sq x 1.3; square core 7.4 sq in three storeys to 22.1; terrace with parapet; '
         'octagonal stage r 2.9 to 31.9; glazed lantern; dark dome to 36.1; granite sheet r 12 at z 2.5.')

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('eiffel_tower', 'kremlin', 'angkor_wat'))
