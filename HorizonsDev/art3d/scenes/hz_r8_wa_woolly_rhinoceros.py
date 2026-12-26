# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_woolly_rhinoceros (reskin of ART_DEF_UNIT_WHITE_RHINO): the white rhinoceros repainted
as a woolly rhinoceros.

Brief (art_WA.tsv): long shaggy reddish-brown to dark brown hair over the whole body, longest on neck, shoulders and
belly; dark horns; the texture must read as fur, not bare hide.

Donor: Art/Units/animals/Whiterhino/Whiterhino.nif (skinned; WA's art define keeps the donor's KFM
Art/Units/Panther/Panther.kfm), texture RhinocerosWhite_Adult_F.dds (128 DXT1, 8 mips). The hair is painted as
strands hanging down: noise in model space stretched along the vertical (so the streaks run down the flanks and over
UV seams alike), longer, darker and denser on neck, shoulders and belly; the donor's skin folds are kept only as soft
form shading. The horns (the donor's golden texels on the head) become dark. What the texture cannot do: the outline
stays the smooth outline of a bare-skinned rhino - the fur reads from the colour and the streaks, not the silhouette.

    python scenes/hz_r8_wa_woolly_rhinoceros.py      -> out/hz_r8_wa_woolly_rhinoceros/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='woolly_rhinoceros', art='ART_DEF_UNIT_WHITE_RHINO', donor_rel='Art/Units/animals/Whiterhino',
           nifs=[('Whiterhino.nif', 'hz_woolly_rhinoceros.nif')],
           textures={'RhinocerosWhite_Adult_F.dds': ('hz_woolly_rhinoceros.dds', 4)},
           focus=((0.0, -1.5, 1.1), 40.0), terrain='tundra')

RED = (120, 78, 48)
BROWN = (86, 57, 38)
DARK = (62, 44, 32)
HORN = (58, 50, 44)

PROBES = {'head': (90, 25), 'body': (70, 70), 'legs_r': (88, 108), 'legs_f': (26, 110), 'eye': (41, 25),
          'sole_f': (49, 111), 'sole_r': (61, 120), 'lip_a': (6, 80), 'lip_b': (7, 68)}


def strands(P, width, length, seed):
    """Hanging hair: noise of P scaled 1/width across and 1/length along the vertical, 0..1."""
    Q = P / np.array([width, width, length])
    return C.fbm3(Q, 1.0, 3, seed)


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k + k // 2, y * k + k // 2)) for r, (x, y) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    P, N = A['P'], A['N']
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=2.0 * k, ref_mask=(isl == role['body']), detail_pow=0.35,
                                 detail_clip=(0.8, 1.2), broad_pow=0.5)
    # where the hair is longest: neck, shoulders (the hump), belly, lower flanks
    longh = np.clip(C.smooth(-0.6, -1.0, y) * C.smooth(0.9, 1.3, z) * C.smooth(-1.7, -1.3, y) +
                    C.blob(P, (0.0, -0.75, 1.55), (0.6, 0.6, 0.5), soft=1.0) +
                    C.smooth(0.85, 0.55, z) * C.smooth(0.2, -0.4, N[..., 2]), 0, 1)
    s_short = 0.5 * (strands(P, 0.055, 0.40, 3) + strands(P + 0.37, 0.07, 0.55, 13))
    s_long = 0.5 * (strands(P, 0.06, 1.0, 7) + strands(P + 0.21, 0.08, 1.4, 17))
    s = s_short * (1 - longh) + s_long * longh
    lock = C.fbm3(P / np.array([0.25, 0.25, 0.9]), 1.0, 2, 11)
    col = C.mix3(C.rgb(DARK), C.rgb(BROWN), C.rgb(RED), np.clip(0.55 + 0.35 * (lock - 0.5) + 0.25 * C.smooth(0.9, 1.6, z)
                                                                 - 0.45 * longh, 0, 1))
    streak = 0.52 + 0.90 * C.smooth(0.38, 0.62, s)
    col = col * streak[..., None]
    col = C.lay(col, C.rgb(DARK) * 0.85, C.smooth(0.55, 0.25, z) * 0.6)        # lower legs darker
    head = I['head']
    horn = head * C.smooth(0.21, 0.27, src[..., 0] - src[..., 2])          # the donor's golden horn texels
    shaded = col * broad[..., None] * detail[..., None]
    shaded = C.lay(shaded, C.rgb(HORN) * (0.8 + 0.5 * L[..., None]), horn)
    shaded = C.lay(shaded, src * 0.8, I['eye'] + I['sole_f'] + I['sole_r'])
    shaded = C.lay(shaded, src * np.array([0.7, 0.62, 0.58]), I['lip_a'] + I['lip_b'])
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
