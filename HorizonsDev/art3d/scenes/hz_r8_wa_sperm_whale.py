# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_sperm_whale (reskin of ART_DEF_UNIT_HUMPBACK_WHALE): the humpback repainted as a sperm
whale.

Brief (art_WA.tsv): uniform dark grey to brownish-grey wrinkled skin, white lips and mouth lining; paint out the
humpback's white flippers, throat grooves and knobs.

Donor: Art/Units/Animals/Blue_Whale/Whale.nif + Whale_FX.nif (484-triangle skinned body, own Whale.kfm kept, plus wave
and ripple sheets), textures Whale_128.dds (128 DXT1 WITHOUT mip levels - written the same), Whale_128_gloss.dds (the
gloss map, repainted to an even wrinkled gloss), Waves.dds and Ripple.dds (the water effects, copied unchanged beside
the copy) and Environment_FX_BlueMetal.dds (named by the model but not in its game folder - the same for the copy).
What the texture cannot do: the humpback's slim head and long flippers stay that shape; the sperm whale's great square
head is not there.

    python scenes/hz_r8_wa_sperm_whale.py      -> out/hz_r8_wa_sperm_whale/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

WAVES = ('Waves', 'Editable Poly@#1', 'Editable Poly@#2', 'Editable Poly@#3')
CFG = dict(key='sperm_whale', art='ART_DEF_UNIT_HUMPBACK_WHALE', donor_rel='Art/Units/Animals/Blue_Whale',
           nifs=[('Whale.nif', 'hz_sperm_whale.nif'), ('Whale_FX.nif', 'hz_sperm_whale_fx.nif')],
           textures={'Whale_128.dds': ('hz_sperm_whale.dds', 4), 'Whale_128_gloss.dds': ('hz_sperm_whale_gloss.dds', 4)},
           copies=['Waves.dds', 'Ripple.dds'], exclude=WAVES, preview_scale=45.0,
           focus=((0.0, -1.5, 0.2), 60.0), terrain='sea')

SKIN = (86, 82, 80)
BACK = (70, 66, 64)
BROWNISH = (98, 88, 80)
WHITE = (226, 224, 218)


def wrinkles(P):
    """Fine corrugations across the body (ridged noise varying fast along the body axis)."""
    r = 1 - np.abs(C.fbm3(P / np.array([0.35, 0.035, 0.12]), 1.0, 2, 4) - 0.5) * 2
    return C.smooth(0.55, 0.9, r)


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    P, N = A['P'], A['N']
    y, z = P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    wr = wrinkles(P) * C.smooth(-1.3, -0.9, y)              # wrinkled behind the head
    if tex == 'Whale_128_gloss.dds':
        g = 0.42 - 0.18 * wr + 0.06 * (C.fbm3(P, 1 / 0.2, 2, 6) - 0.5)
        return np.repeat(np.clip(g, 0, 1)[..., None], 3, -1)
    detail, broad, L = C.shading(src, cov, sigma=1.5 * k, detail_pow=0.25, detail_clip=(0.85, 1.15), broad_pow=0.2)
    col = np.zeros(src.shape)
    col[:] = C.rgb(SKIN)
    col = C.lay(col, C.rgb(BROWNISH), C.smooth(0.45, 0.65, C.fbm3(P, 1 / 0.5, 2, 9)) * 0.6)
    col = C.lay(col, C.rgb(BACK), C.smooth(0.3, 0.8, N[..., 2]) * 0.6)
    col = col * (1 - 0.16 * wr)[..., None]
    lips = C.smooth(-1.40, -1.55, y) * C.smooth(0.17, 0.11, z)
    col = C.lay(col, C.rgb(WHITE), lips)
    shaded = col * broad[..., None] * detail[..., None]
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
