# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_white_stork (reskin of ART_DEF_UNIT_FLAMINGO): the flying flamingo repainted as a white
stork.

Brief (art_WA.tsv): pure white body and neck, black flight feathers along the back edge of the wings, bright red bill
and legs; no pink anywhere.

Donor: Art/Units/Animals/Flamingo/Flamingo.nif (590 triangles, a flamingo in flight: neck stretched forward, legs
trailing - as storks fly), whose texture is EMBEDDED in the model (NiPixelData, 512 x 512 DXT1, 10 mip levels; the
128 px FlamingoGreater_Adult_M.dds beside it in the game folder is not what the model shows). The re-skin replaces the
embedded pixels in place (same size, format and levels) and renames the embedded texture's label to hz_white_stork.dds.
The flamingo's wing pattern - coloured coverts, black flight feathers along the trailing edge - is the stork's, so the
black band is kept where the donor painted it and everything else becomes white; bill and legs red.

    python scenes/hz_r8_wa_white_stork.py      -> out/hz_r8_wa_white_stork/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='white_stork', art='ART_DEF_UNIT_FLAMINGO', donor_rel='Art/Units/Animals/Flamingo',
           nifs=[('Flamingo.nif', 'hz_white_stork.nif')],
           textures={'FlamingoGreater_Adult_M.dds': ('hz_white_stork.dds', 1)},
           focus=((0.0, -38.0, 42.0), 14.0), terrain='grassland')

WHITE = (240, 240, 236)
BLACK = (30, 30, 33)
RED = (206, 46, 34)
EYE = (24, 20, 18)

PROBES = {'body': (200, 400), 'wing_up': (300, 300), 'wing_down': (300, 100), 'leg_a': (66, 120),
          'leg_b': (17, 120), 'leg_c': (38, 120), 'leg_d': (90, 120), 'foot_a': (140, 180), 'foot_b': (132, 30),
          'bill': (95, 491), 'eyepiece': (37, 441)}


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k, y * k)) for r, (x, y) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    P = A['P']
    y = P[..., 1]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=6.0, ref_mask=(isl == role['body']), detail_pow=0.55,
                                 detail_clip=(0.7, 1.3), broad_pow=0.25)
    wings = I['wing_up'] + I['wing_down']
    flight = wings * C.smooth(0.30, 0.18, L)                  # the donor's black flight feathers
    col = np.zeros(src.shape)
    col[:] = C.rgb(WHITE)
    col = C.lay(col, C.rgb(BLACK), flight)
    head = I['body'] + I['bill'] + I['eyepiece']
    eye_p = A['P'][int(441 * k), int(37 * k)]
    bill = head * C.smooth(-42.4, -43.0, y)
    col = C.lay(col, C.rgb(RED), bill)
    legs = I['leg_a'] + I['leg_b'] + I['leg_c'] + I['leg_d'] + I['foot_a'] + I['foot_b']
    col = C.lay(col, C.rgb(RED), legs)
    shaded = col * (broad ** 0.5)[..., None] * detail[..., None]
    shaded = C.lay(shaded, C.rgb(RED) * (0.85 + 0.25 * detail[..., None]), bill + legs)
    eye = I['eyepiece'] * C.blob(P, eye_p, (0.9, 0.9, 0.9), soft=0.5)
    shaded = C.lay(shaded, C.rgb(EYE), eye)
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
