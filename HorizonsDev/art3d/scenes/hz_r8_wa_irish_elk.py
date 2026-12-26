# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_irish_elk (reskin of ART_DEF_UNIT_MOOSE): the bull moose repainted as an Irish elk
(Megaloceros giganteus).

Brief (art_WA.tsv): reddish-brown to fawn coat, a dark hump on the shoulders with a dark stripe running down from it
across the flank, a dark collar on the neck, a pale rump patch, antlers pale bone colour (scaled up to 1.1 - already
in WA's art define).

Donor: Art/Units/Animals/Moose/Moose.nif (skinned, three LOD levels; WA's art define keeps the donor's KFM
Art/Units/Panther/Panther.kfm), textures Moose_Adult_M.dds (128 DXT1, 8 mips: the body seen from the side, legs below),
Moose_Antlers.dds (64 DXT1 with 1-bit alpha, kept) and Moose_Beard.dds (64 DXT1, 1-bit alpha: the moose's bell, drawn
by an alpha-tested shape - made fully transparent here, as the Irish elk had no dewlap). Coat markings after the cave
paintings of Cougnac (dark hump and flank line) placed on the bind-pose model. What the texture cannot do: the antlers
keep the moose's span (the Irish elk's reached over three metres) and the head keeps the moose's long drooping nose.

    python scenes/hz_r8_wa_irish_elk.py      -> out/hz_r8_wa_irish_elk/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='irish_elk', art='ART_DEF_UNIT_MOOSE', donor_rel='Art/Units/Animals/Moose',
           nifs=[('Moose.nif', 'hz_irish_elk.nif')],
           textures={'Moose_Adult_M.dds': ('hz_irish_elk.dds', 4), 'Moose_Antlers.dds': ('hz_irish_elk_antlers.dds', 4),
                     'Moose_Beard.dds': ('hz_irish_elk_bell.dds', 4)},
           focus=((0.0, -1.2, 1.9), 40.0), terrain='grassland')

COAT = (172, 118, 76)
FAWN = (198, 160, 116)
DARK = (74, 52, 40)
CREAM = (228, 214, 186)
LEGS = (120, 88, 64)
BONE = (218, 208, 184)

PROBES = {'body': (60, 30), 'soles_a': (8, 92), 'soles_b': (9, 115), 'eye': (114, 60)}


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    P, N = A['P'], A['N']
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    if tex == 'Moose_Beard.dds':           # the bell: transparent everywhere (its shape is alpha-tested)
        col = np.zeros(src.shape)
        col[:] = C.rgb(DARK)
        return np.concatenate([col, np.zeros(src.shape[:2] + (1,))], -1)
    if tex == 'Moose_Antlers.dds':
        # Game frames (2026-11-15, rework round): the antler shapes have NO NiAlphaProperty, so the texture's
        # punch-through texels are not cut out - they draw as black (the live moose shows the same black patches).
        # Many antler faces map onto those texels. Fix: every texel opaque and bone-coloured (alpha unused by the
        # model); the donor's painted part keeps its shading, the former black part gets plain bone with noise.
        op = ctx['alpha'] > 0.5
        detail, broad, L = C.shading(src, cov & op, sigma=1.5 * k, detail_pow=0.7)
        col = np.zeros(src.shape)
        col[:] = C.rgb(BONE)
        col = C.lay(col, C.rgb((178, 164, 136)), C.smooth(0.0, -0.5, N[..., 2]) * 0.5)
        shade = np.where(op, (broad ** 0.5) * detail, 0.92 + 0.16 * C.fbm3(P, 1 / 0.08, 2, 4))
        col = np.clip(col * shade[..., None], 0, 1)
        return np.concatenate([col, np.ones(src.shape[:2] + (1,))], -1)
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k + k // 2, y_ * k + k // 2)) for r, (x, y_) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    detail, broad, L = C.shading(src, cov, sigma=1.5 * k, ref_mask=(isl == role['body']), detail_pow=0.75)
    col = np.zeros(src.shape)
    col[:] = C.rgb(COAT)
    col = C.lay(col, C.rgb(FAWN), C.smooth(1.75, 1.35, z) * C.smooth(0.6, 0.9, z) * 0.7)
    col = C.lay(col, C.rgb(FAWN), C.smooth(0.0, -0.5, N[..., 2]) * C.smooth(1.0, 1.3, z) * 0.6)     # belly
    col = C.lay(col, C.rgb(LEGS), C.smooth(1.0, 0.7, z))
    # the dark hump and the flank line running down and back from it; the dark collar on the lower neck
    hump = C.blob(P, (0.0, -0.30, 2.32), (0.46, 0.46, 0.30), soft=0.8)
    stripe = C.capsule(P, (0.40, -0.10, 2.02), (0.46, 0.50, 1.32), 0.11, soft=0.9)
    collar = C.smooth(-1.10, -1.00, y) * C.smooth(-0.62, -0.74, y) * C.smooth(2.15, 1.95, z)
    col = C.lay(col, C.rgb(DARK), np.clip(hump + stripe + collar * 0.9, 0, 1))
    # pale rump patch round the tail
    rump = C.smooth(1.15, 1.35, y) * C.smooth(0.0, 0.5, N[..., 1]) * C.smooth(1.3, 1.6, z)
    col = C.lay(col, C.rgb(CREAM), rump)
    # head: the moose's dark long nose a little lighter, reddish-brown face
    col = C.lay(col, C.rgb((140, 98, 68)), C.smooth(-1.45, -1.65, y) * C.smooth(1.8, 1.6, z) * 0.6)
    shaded = col * (broad ** 0.45)[..., None] * detail[..., None]
    shaded = C.lay(shaded, src * 0.9, I['soles_a'] + I['soles_b'] + I['eye'])
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
