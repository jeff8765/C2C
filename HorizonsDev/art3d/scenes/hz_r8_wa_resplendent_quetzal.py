# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_resplendent_quetzal (reskin of ART_DEF_UNIT_MACAW): the blue-and-yellow macaw repainted
as a male resplendent quetzal.

Brief (art_WA.tsv): iridescent emerald-green head, back and wings, crimson breast and belly, white under the tail,
small yellow bill; long green tail plumes where the macaw's tail is.

Donor: Art/Units/Animals/Macaw/Macaw.nif (404 triangles, an upright bird with the wings spread and the long tail
hanging down and back), texture Macaw_Adult_F.dds (128 DXT1, 8 mips). Islands (hz_r8_wa_look.py): upper wing,
underwing, body side, breast front, head, crown, eye, tail, legs, feet. The macaw's tail stands in for the quetzal's
long upper tail coverts (green on the side the game camera sees; the forward-facing side white like the male's
undertail). The macaw's big hooked bill stays the model's shape; painted small-bill yellow only at its tip.

    python scenes/hz_r8_wa_resplendent_quetzal.py      -> out/hz_r8_wa_resplendent_quetzal/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='resplendent_quetzal', art='ART_DEF_UNIT_MACAW', donor_rel='Art/Units/Animals/Macaw',
           nifs=[('Macaw.nif', 'hz_resplendent_quetzal.nif')],
           textures={'Macaw_Adult_F.dds': ('hz_resplendent_quetzal.dds', 4)},
           focus=((0.0, -0.15, 0.45), 18.0), terrain='lush')

EMERALD = (38, 150, 72)
GOLDGREEN = (112, 162, 52)
BLUEGREEN = (30, 120, 112)
DARKWING = (26, 44, 36)
CRIMSON = (192, 22, 40)
WHITE = (236, 236, 230)
UNDER = (70, 72, 70)
BILL = (232, 192, 62)
FEET = (110, 96, 76)

PROBES = {'head': (80, 12), 'wing_up': (40, 40), 'leg_a': (92, 42), 'body': (102, 95), 'leg_b': (80, 42),
          'front': (45, 115), 'feet': (98, 67), 'crown': (109, 5), 'wing_down': (48, 80), 'throat': (111, 122),
          'tail': (110, 55), 'eye': (12, 84)}


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k + k // 2, y * k + k // 2)) for r, (x, y) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    P, N = A['P'], A['N']
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=1.5 * k, ref_mask=(isl == role['wing_up']), detail_pow=0.7)
    sheen = C.fbm3(P, 1 / 0.12, 2, seed=5)
    green = C.mix3(C.rgb(GOLDGREEN), C.rgb(EMERALD), C.rgb(BLUEGREEN), np.clip(sheen * 1.4 - 0.2 + 0.25 * N[..., 1], 0, 1))
    col = green.copy()
    # wings: the dark flight feathers stay dark (the donor's darkest wing texels), underwing grey-black
    col = C.lay(col, C.rgb(DARKWING), I['wing_up'] * C.smooth(0.30, 0.18, L))
    col = C.lay(col, C.rgb(UNDER), I['wing_down'])
    # breast and belly crimson below the green upper breast; white under the tail
    lower = C.smooth(0.40, 0.30, z) * C.smooth(-0.05, -0.40, N[..., 1])
    col = C.lay(col, C.rgb(CRIMSON), (I['body'] + I['front'] + I['throat']) * lower)
    col = C.lay(col, C.rgb(CRIMSON), I['front'] * C.smooth(0.42, 0.34, z))
    col = C.lay(col, C.rgb(WHITE), I['tail'] * C.smooth(-0.10, -0.40, N[..., 1]) * C.smooth(-0.20, -0.08, z))
    col = C.lay(col, C.rgb(WHITE), (I['body'] + I['front']) * C.smooth(0.08, -0.02, z) * C.smooth(0.0, -0.3, N[..., 2]))
    col = C.lay(col, C.rgb(FEET), I['leg_a'] + I['leg_b'] + I['feet'])
    shaded = col * (broad ** 0.4)[..., None] * detail[..., None]
    # bill: the macaw's dark bill (darkest head texels in front) becomes a small yellow one; the eye stays dark
    bill = (I['head'] + I['throat']) * C.smooth(0.22, 0.12, L) * C.smooth(-0.18, -0.24, y)
    shaded = C.lay(shaded, C.rgb(BILL) * (0.8 + 0.4 * L[..., None]), bill)
    shaded = C.lay(shaded, src * 0.6, I['eye'])
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
