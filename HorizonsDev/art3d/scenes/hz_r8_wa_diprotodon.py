# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_diprotodon (reskin of ART_DEF_UNIT_WOMBAT): the common wombat repainted as a Diprotodon.

Brief (art_WA.tsv): coarse brown-grey fur, darker legs and feet, paler face and belly; the model is scaled up to 2.2
so that it stands as large as a rhinoceros (already in WA's art define, fScale 28.6).

Donor: Art/Units/animals/Wombat/Wombat.nif (3,080 triangles; WA's art define keeps the donor's KFM
Art/Units/Panther/Panther.kfm), textures WombatCommon_Adult_F.dds (128 x 64 DXT1, no mip levels - written the same) and
wombatteeth.dds (the teeth, copied unchanged beside the model under its own name). Diprotodon was the giant relative
of wombats and koalas, so the wombat's shape is a fair likeness; the coat is darker, coarser and browner.

    python scenes/hz_r8_wa_diprotodon.py      -> out/hz_r8_wa_diprotodon/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='diprotodon', art='ART_DEF_UNIT_WOMBAT', donor_rel='Art/Units/animals/Wombat',
           nifs=[('Wombat.nif', 'hz_diprotodon.nif')],
           textures={'WombatCommon_Adult_F.dds': ('hz_diprotodon.dds', 4)}, copies=['wombatteeth.dds'],
           focus=((0.0, -1.4, 1.1), 50.0), terrain='scrub')

FUR = (118, 100, 82)
FUR_TOP = (104, 88, 72)
DARK = (70, 58, 48)
PALE = (168, 152, 132)

PROBES = {'body': (80, 30), 'head': (17, 40), 'sole_a': (10, 8), 'sole_b': (29, 6), 'nose': (9, 22),
          'ear_a': (119, 5), 'ear_b': (105, 4), 'mouth': (119, 19)}


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k + k // 2, y * k + k // 2)) for r, (x, y) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    P, N = A['P'], A['N']
    y, z = P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=1.5 * k, ref_mask=(isl == role['body']), detail_pow=0.95,
                                 detail_clip=(0.5, 1.7))
    coarse = C.fbm3(P / np.array([0.05, 0.05, 0.12]), 1.0, 2, 5)              # coarse hair, a little streaky
    col = np.zeros(src.shape)
    col[:] = C.rgb(FUR)
    col = C.lay(col, C.rgb(FUR_TOP), C.smooth(0.3, 0.8, N[..., 2]) * 0.7)
    col = C.lay(col, C.rgb(DARK), C.smooth(0.65, 0.40, z))                    # legs and feet
    col = C.lay(col, C.rgb(PALE), C.smooth(-0.05, -0.55, N[..., 2]) * C.smooth(0.5, 0.75, z) * 0.75)   # belly
    col = C.lay(col, C.rgb(PALE), (I['head'] + I['nose']) * C.smooth(1.45, 1.15, z) * 0.6)          # face
    col = col * (0.85 + 0.3 * coarse)[..., None]
    shaded = col * (broad ** 0.5)[..., None] * detail[..., None]
    shaded = C.lay(shaded, src * 0.8, I['sole_a'] + I['sole_b'] + I['mouth'])
    # the wombat's dark nose pad and eyes stay dark
    shaded = C.lay(shaded, src * 0.7, (I['head'] + I['nose']) * C.smooth(0.16, 0.08, L))
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
