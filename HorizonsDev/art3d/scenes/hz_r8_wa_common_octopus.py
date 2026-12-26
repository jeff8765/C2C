# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_common_octopus (reskin of ART_DEF_UNIT_KRAKEN): the purple giant squid ("kraken") repainted
as a common octopus.

Brief (art_WA.tsv): mottled reddish-brown to orange skin with pale flecks and pale suckers; no fins painted (the
model is scaled down to 0.6 - already in WA's art define, fScale 0.294).

Donor: Art/Units/Animals/Kraken/krake.nif (eight arms radiating from a mantle - the bind pose has no fins to hide;
own KFM Art/Units/animals/Kraken/krake.kfm kept), texture krake.dds (128 DXT1, 8 mips: mantle, arm tops, arm
undersides with sucker rows, the oral star with the beak, the web). Upper skin: reddish-brown mottled with orange and
dark patches plus sparse pale flecks, all placed on the model's surface; suckers and the underside pale, keeping the
donor's sucker pattern as shading.

    python scenes/hz_r8_wa_common_octopus.py      -> out/hz_r8_wa_common_octopus/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='common_octopus', art='ART_DEF_UNIT_KRAKEN', donor_rel='Art/Units/Animals/Kraken',
           nifs=[('krake.nif', 'hz_common_octopus.nif')],
           textures={'krake.dds': ('hz_common_octopus.dds', 4)}, terrain='coast')

BASE = (150, 72, 42)
ORANGE = (204, 112, 56)
DARK = (94, 42, 28)
FLECK = (232, 204, 176)
PALE = (228, 192, 172)

PROBES = {'mantle': (100, 40), 'arm_top': (60, 100), 'arm_under': (50, 118), 'oral': (20, 65), 'web': (60, 40),
          'beak': (48, 44), 'chevron': (72, 78), 'mantle_b': (30, 20)}


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k + k // 2, y * k + k // 2)) for r, (x, y) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    P, N = A['P'], A['N']
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=1.5 * k, detail_pow=0.7)
    m1 = C.fbm3(P, 1 / 6.0, 3, 3)
    m2 = C.fbm3(P, 1 / 2.5, 2, 5)
    col = C.mix3(C.rgb(DARK), C.rgb(BASE), C.rgb(ORANGE), np.clip(0.5 + 1.3 * (m1 - 0.5) + 0.6 * (m2 - 0.5), 0, 1))
    F1, _, _ = C.surface_worley(P, C.surface_points(ctx['shapes'], 4.0, 7))
    fleck = C.smooth(0.9, 0.5, F1) * C.smooth(0.45, 0.6, C.fbm3(P, 1 / 3.0, 2, 9))
    col = C.lay(col, C.rgb(FLECK), fleck * 0.85)
    under = np.clip(I['arm_under'] + I['oral'] + I['beak'] + I['chevron'], 0, 1)
    under = np.maximum(under, C.smooth(-0.2, -0.6, N[..., 2]) * (1 - I['mantle'] - I['mantle_b']) * 0.8)
    col = C.lay(col, C.rgb(PALE), under)
    shaded = col * (broad ** 0.4)[..., None] * detail[..., None]
    # the beak in the middle of the oral star stays the donor's dark
    shaded = C.lay(shaded, src * 0.8, I['beak'] * C.smooth(0.25, 0.15, L))
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
