# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_elephant_seal (reskin of ART_DEF_UNIT_SEALION_LAND): the California sea lion repainted
as an elephant seal bull.

Brief (art_WA.tsv): grey-brown skin, the neck and chest mottled pink and scarred, a large drooping nose shaded onto the
snout (the model is scaled up to 1.4 - already in WA's art define, fScale 4.2).

Donor: Art/Units/Animals/sealion_land/sealion_land.nif (932 triangles, a sea lion sitting up on its fore flippers;
WA's art define keeps the donor's KFM Art/Units/Viking_Berserker/Berserker.kfm), whose texture is EMBEDDED (NiPixelData
512 x 512, pixel format 5 = DXT3 - its alpha decodes smoothly as 4-bit DXT3 alpha and matches the external copy's
cut-outs; 10 levels). The alpha half of every DXT3 block (the whisker cards' cut-outs) is kept byte for byte; only the
colour is repainted. The bull's chest shield is mottled pink with grey blotches and pale scar lines; the proboscis is a
darker fleshy band shaded from the forehead down over the muzzle. What the texture cannot do: the sea lion's slim
pointed head stays its shape - the nose is suggested by shading only.

    python scenes/hz_r8_wa_elephant_seal.py      -> out/hz_r8_wa_elephant_seal/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='elephant_seal', art='ART_DEF_UNIT_SEALION_LAND', donor_rel='Art/Units/Animals/sealion_land',
           nifs=[('sealion_land.nif', 'hz_elephant_seal.nif')],
           textures={'SeaLionCalifornia_Adult_F.dds': ('hz_elephant_seal.dds', 1)},
           focus=((0.0, -7.5, 9.5), 40.0), terrain='coast')

SKIN = (118, 104, 92)
BACK = (98, 86, 76)
BELLY = (148, 134, 120)
PINK = (192, 142, 130)
BLOTCH = (128, 108, 100)
SCAR = (226, 206, 194)
NOSE = (82, 68, 64)
FLIPPER = (72, 64, 58)

PROBES = {'hind': (80, 250), 'body': (300, 100), 'fore': (330, 440), 'head_a': (160, 280), 'whiskers': (230, 300),
          'face': (400, 270)}


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k, y * k)) for r, (x, y) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    P, N = A['P'], A['N']
    y, z = P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=6.0, ref_mask=(isl == role['body']), detail_pow=0.6)
    col = np.zeros(src.shape)
    col[:] = C.rgb(SKIN)
    col = C.lay(col, C.rgb(BACK), C.smooth(0.2, 0.7, N[..., 2]) * 0.7)
    col = C.lay(col, C.rgb(BELLY), C.smooth(-0.1, -0.6, N[..., 2]) * C.smooth(6.0, 3.0, z) * 0.6)
    # the chest shield: front of the neck and chest, mottled pink with grey blotches and pale scars
    chest = C.smooth(-2.5, -4.0, y) * C.smooth(-9.8, -8.8, y) * C.smooth(3.0, 4.5, z) * C.smooth(11.2, 10.0, z) * \
        C.smooth(-0.05, -0.35, N[..., 1])
    blotch = C.smooth(0.56, 0.68, C.fbm3(P, 1 / 0.8, 3, 3))       # irregular grey patches of old skin
    mott = C.fbm3(P, 1 / 0.5, 3, 7)
    scars = C.smooth(0.965, 0.99, 1 - np.abs(C.fbm3(P / np.array([0.25, 0.9, 0.9]), 1.0, 2, 9) - 0.5) * 2) * \
        C.smooth(0.55, 0.75, C.fbm3(P, 1 / 1.5, 2, 21))
    shield = C.lay(np.broadcast_to(C.rgb(PINK), src.shape).copy() * (0.88 + 0.24 * mott)[..., None], C.rgb(BLOTCH),
                   blotch * 0.8)
    shield = C.lay(shield, C.rgb(SCAR), scars)
    col = C.lay(col, shield, chest * (0.75 + 0.25 * C.smooth(0.4, 0.6, mott)))
    # the proboscis, shaded from the forehead down over the muzzle
    nose = C.capsule(P, (0.0, -8.0, 12.0), (0.0, -10.6, 10.2), 1.25, soft=1.0)
    col = C.lay(col, C.rgb(NOSE) * (1 + 0.35 * C.smooth(0.2, 0.7, N[..., 2]))[..., None], nose * 0.92)
    col = C.lay(col, C.rgb(FLIPPER), I['fore'] * 0.8 + I['hind'] * C.smooth(9.0, 12.0, y) * 0.8)
    pale = np.clip(chest, 0, 1)
    shaded = col * (broad ** (0.5 - 0.3 * pale))[..., None] * detail[..., None]
    # mouth, whiskers and eyes as the donor painted them (the whisker cards keep their cut-outs: alpha kept)
    shaded = C.lay(shaded, src, I['whiskers'])
    shaded = C.lay(shaded, src * 0.8, (I['face'] + I['head_a']) * C.smooth(0.12, 0.06, L))
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
