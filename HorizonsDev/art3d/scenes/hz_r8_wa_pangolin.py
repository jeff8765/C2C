# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_pangolin (reskin of ART_DEF_UNIT_ARMADILLO): the nine-banded armadillo repainted as a
pangolin.

Brief (art_WA.tsv): overlapping olive-brown to golden-brown scales over back, sides and tail, painted like large
pine-cone scales; pale, sparsely haired face and belly (the model is scaled up to 1.2 - already in WA's art define,
fScale 30).

Donor: Art/Units/animals/Armadillo/Armadillo.nif (2,208 triangles; WA's art define keeps the donor's KFM
Art/Units/Panther/Panther.kfm), texture armadilloninebanded_adult_f.dds (128 DXT1, 8 mips: body and head seen from the
side, the tail strip, feet, ears). Each scale is a cell of points spread over the model's surface: lighter toward its
free rear edge (scales overlap toward the tail), a dark shadow line where the next scale lies over it, so the rows read
on the back, the sides and the tail and continue across the strip seams. What the texture cannot do: the armadillo's
long thin tail stays thin (a pangolin's is broad and scaled almost as wide as the body).

    python scenes/hz_r8_wa_pangolin.py      -> out/hz_r8_wa_pangolin/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='pangolin', art='ART_DEF_UNIT_ARMADILLO', donor_rel='Art/Units/animals/Armadillo',
           nifs=[('Armadillo.nif', 'hz_pangolin.nif')],
           textures={'armadilloninebanded_adult_f.dds': ('hz_pangolin.dds', 4)}, terrain='lush',
           focus=((0.0, -0.4, 0.4), 26.0))

OLIVE = (122, 98, 60)
GOLD = (172, 134, 74)
EDGE = (54, 42, 30)
PALE = (212, 194, 170)
FEET = (96, 80, 62)

PROBES = {'body': (64, 100), 'hind': (18, 25), 'fore': (66, 26), 'tail': (50, 59)}


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k + k // 2, y * k + k // 2)) for r, (x, y) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    small = np.isin(isl, [i for i in np.unique(isl) if i >= 0 and i not in role.values()]).astype(np.float64)
    P, N = A['P'], A['N']
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=1.5 * k, ref_mask=(isl == role['body']), detail_pow=0.25,
                                 detail_clip=(0.85, 1.15), broad_pow=0.3)
    sh = ctx['shapes']
    pts = C.surface_points(sh, 0.085, 5)
    F1, F2, idx = C.surface_worley(P, pts)
    dy = (P[..., 1] - pts[idx][..., 1]) / 0.085            # -0.5 .. 0.5 across a scale, + toward the tail
    scale_tone = C.smooth(-0.6, 0.6, dy)                    # lighter toward the free rear edge
    edge = C.smooth(0.016, 0.004, F2 - F1) * C.smooth(-0.1, 0.3, dy)    # shadow under the next scale's edge
    hue = C.fbm3(P, 1 / 0.4, 2, 3)
    base = C.mix3(C.rgb(OLIVE) * 0.85, C.rgb(OLIVE), C.rgb(GOLD), np.clip(0.25 + 0.6 * scale_tone + 0.5 * (hue - 0.5), 0, 1))
    col = C.lay(base, C.rgb(EDGE), edge * 0.85)
    # pale, sparsely haired face (in front of the ears) and belly
    # snout, cheeks and throat pale; the top of the head scaled back to near the snout
    face = C.smooth(-0.64, -0.74, y) * (1 - C.smooth(0.25, 0.55, N[..., 2]) * C.smooth(-0.92, -0.84, y))
    belly = C.smooth(-0.15, -0.55, N[..., 2]) * C.smooth(0.30, 0.18, z)
    pale = np.clip(face + belly, 0, 1) * (1 - I['tail'])
    col = C.lay(col, C.rgb(PALE) * (0.92 + 0.12 * C.fbm3(P, 1 / 0.05, 2, 8))[..., None], pale)
    col = C.lay(col, C.rgb(FEET), (I['hind'] + I['fore']) * C.smooth(0.10, 0.04, z))
    shaded = col * broad[..., None] * detail[..., None]
    shaded = C.lay(shaded, src * np.array([0.95, 0.85, 0.8]), small)          # eyes, ear pieces as painted
    # the claws: the donor's darkest foot texels
    shaded = C.lay(shaded, src * 0.7, (I['hind'] + I['fore']) * C.smooth(0.25, 0.15, L))
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
