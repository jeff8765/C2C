# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_wild_yak (reskin of ART_DEF_UNIT_MUSKOX): the musk ox repainted as a wild yak.

Brief (art_WA.tsv): near-black to dark brown coat, the long shaggy skirt of hair reaching the ground, a greyish
muzzle, horns pale grey; keep the musk ox's shape (scaled up to 1.1 - already in WA's art define).

Donor: Art/Units/Animals/Muskox/Muskox.nif (704-triangle body + four alpha-tested, double-sided fur skirts, three LOD
levels; WA's art define keeps the donor's KFM Art/Units/Panther/Panther.kfm), textures MuskOx_Adult_map.dds (128 DXT1,
8 mips: the body seen from the side, legs as vertical strips with pale stockings, horns top right) and
MuskOx_Adult_FUR_map.dds (128 DXT1 with 1-bit alpha: the hanging hair, its cut-out strands kept exactly). The yak's
legs lose the musk ox's pale stockings. What the texture cannot do: the musk ox's helmet-like horn boss and down-curved
horns stay that shape (a wild yak's horns curve up and out).

    python scenes/hz_r8_wa_wild_yak.py      -> out/hz_r8_wa_wild_yak/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='wild_yak', art='ART_DEF_UNIT_MUSKOX', donor_rel='Art/Units/Animals/Muskox',
           nifs=[('Muskox.nif', 'hz_wild_yak.nif')],
           textures={'MuskOx_Adult_map.dds': ('hz_wild_yak.dds', 4), 'MuskOx_Adult_FUR_map.dds': ('hz_wild_yak_fur.dds', 4)},
           wrap=True, focus=((0.0, -1.0, 0.9), 40.0), terrain='tundra')

COAT = (44, 35, 29)
COAT_TOP = (58, 46, 38)
MUZZLE = (120, 114, 106)
HORN = (198, 196, 190)
HORN_TIP = (92, 90, 86)
HOOF = (40, 38, 36)
TIPS = (92, 76, 62)

PROBES = {'body': (64, 60), 'horn': (115, 15), 'soles_a': (80, 116), 'soles_b': (80, 98)}


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    P, N = A['P'], A['N']
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    if tex == 'MuskOx_Adult_FUR_map.dds':
        detail, broad, L = C.shading(src, cov, sigma=1.5 * k, detail_pow=0.9, detail_clip=(0.45, 1.8))
        col = np.zeros(src.shape)
        col[:] = C.rgb(COAT)
        col = C.lay(col, C.rgb(TIPS), C.smooth(0.55, 0.85, L) * 0.6)          # lighter strand ends
        return np.clip(col * broad[..., None] * detail[..., None], 0, 1)
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k + k // 2, y_ * k + k // 2)) for r, (x, y_) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    detail, broad, L = C.shading(src, cov, sigma=1.5 * k, ref_mask=(isl == role['body']), detail_pow=0.85,
                                 detail_clip=(0.5, 1.7))
    col = np.zeros(src.shape)
    col[:] = C.rgb(COAT)
    col = C.lay(col, C.rgb(COAT_TOP), C.smooth(0.2, 0.7, N[..., 2]) * C.smooth(0.9, 1.2, z) * 0.7)
    muzzle = C.smooth(-1.20, -1.30, y) * C.smooth(1.05, 0.90, z)
    col = C.lay(col, C.rgb(MUZZLE), muzzle * (1 - I['horn']))
    boss = I['horn'] * C.smooth(-0.95, -0.80, y) * C.smooth(0.31, 0.25, ax)   # the musk ox's forehead boss: hair
    horn = I['horn'] * (1 - boss)
    col = C.lay(col, C.rgb(COAT_TOP), boss)
    col = C.lay(col, C.rgb(HORN), horn)
    col = C.lay(col, C.rgb(HORN_TIP), horn * C.smooth(0.50, 0.60, ax))
    soles = I['soles_a'] + I['soles_b']
    col = C.lay(col, C.rgb(HOOF), soles)
    flat = np.clip(horn + soles, 0, 1)
    # the musk ox's pale stockings are its brightest leg texels: no need to find them - the dark coat colour times
    # a capped detail keeps them dark
    det = np.where(flat > 0.5, detail ** 0.4, np.minimum(detail, 1.25))
    shaded = col * (broad ** 0.5)[..., None] * det[..., None]
    # the eye (a separate small piece, top left) stays the donor's
    eye = (isl >= 0) * C.blob(P, A['P'][int(5 * k), int(10 * k)], (0.05, 0.05, 0.05), soft=0.5) * (1 - I['body'])
    shaded = C.lay(shaded, src, eye)
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
