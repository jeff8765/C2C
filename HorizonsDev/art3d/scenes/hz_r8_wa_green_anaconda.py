# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_green_anaconda (reskin of ART_DEF_UNIT_BALLPYTHON): the ball python repainted as a green
anaconda.

Brief (art_WA.tsv): olive-green body with large round black blotches along the back and smaller black spots with
yellowish centres along the sides, yellowish belly (the model is scaled up to 1.8 - already in WA's art define,
fScale 45).

Donor: Art/Units/Animals/Ballpython/Ballpython.nif (1,043 triangles, a snake stretched out in gentle curves,
double-sided; WA's art define keeps the donor's KFM Art/Units/Panther/Panther.kfm), texture pythonball_adult_m.dds
(128 x 16 DXT3, 8 mips: the skin unrolled, u along the body, v around it; its alpha - no shape of the snake uses it -
is kept byte for byte). The blotches and side spots are placed on the snake's surface (back = surface facing up in
the stretched pose, sides = facing sideways), so they wrap correctly where the strip's edges meet. At this texture's
resolution (about 11 texels round the body) a blotch is two or three texels across.

    python scenes/hz_r8_wa_green_anaconda.py      -> out/hz_r8_wa_green_anaconda/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='green_anaconda', art='ART_DEF_UNIT_BALLPYTHON', donor_rel='Art/Units/Animals/Ballpython',
           nifs=[('Ballpython.nif', 'hz_green_anaconda.nif')],
           textures={'pythonball_adult_m.dds': ('hz_green_anaconda.dds', 4)}, terrain='muddy',
           focus=((0.0, -1.2, 0.08), 30.0))

OLIVE = (96, 104, 52)
OLIVE_DARK = (70, 78, 40)
BLACK = (22, 22, 18)
YELLOW = (206, 184, 92)
BELLY = (198, 182, 104)


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    P, N = A['P'], A['N']
    y, z = P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=1.0 * k, detail_pow=0.35, detail_clip=(0.8, 1.2), broad_pow=0.2)
    up, down = N[..., 2], -N[..., 2]
    sh = ctx['shapes']
    col = np.zeros(src.shape)
    col[:] = C.rgb(OLIVE)
    col = C.lay(col, C.rgb(OLIVE_DARK), C.smooth(0.3, 0.8, up) * 0.6)
    col = C.lay(col, C.rgb(BELLY), C.smooth(-0.1, -0.5, N[..., 2]))
    # large round black blotches along the back (points on the upward-facing surface, paired either side)
    pts_back = C.surface_points(sh, 0.12, 3, where=lambda Q: np.ones(len(Q), bool))
    F1b, _, _ = C.surface_worley(P, pts_back)
    back = C.smooth(0.25, 0.65, up) * C.smooth(0.052, 0.040, F1b)
    # smaller ringed spots on the sides: black ring, yellowish centre
    pts_side = C.surface_points(sh, 0.085, 11)
    F1s, _, _ = C.surface_worley(P, pts_side)
    side = C.smooth(0.45, 0.15, np.abs(up))
    ring = side * C.smooth(0.040, 0.030, F1s)
    centre = side * C.smooth(0.020, 0.013, F1s)
    belly_dots = C.smooth(-0.3, -0.6, N[..., 2]) * C.smooth(0.018, 0.012, F1s)
    col = C.lay(col, C.rgb(BLACK), np.clip(back + ring + belly_dots * 0.8, 0, 1))
    col = C.lay(col, C.rgb(YELLOW), centre)
    # head: darker olive with the dark stripe behind the eye
    head = C.smooth(-1.42, -1.50, y)
    col = C.lay(col, C.rgb(OLIVE_DARK), head * C.smooth(0.0, 0.5, up))
    shaded = col * broad[..., None] * detail[..., None]
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
