# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_andean_condor (reskin of ART_DEF_UNIT_VULTURE): the king vulture repainted as an Andean
condor.

Brief (art_WA.tsv): glossy black body and wings with broad white panels on the upper wings, a white fluffy ruff at the
base of the bare neck, bare dull-red to grey head (the model is scaled up to 1.3 - already in WA's art define).

Donor: Art/Units/Animals/Vulture/Vulture.nif (562 triangles, a perched bird with the wings spread; WA's art define keeps
the donor's KFM Art/Units/animals/Hawk/bird.kfm), texture VultureKing_Adult_F.dds (128 DXT1, 8 mips). Islands (from
hz_r8_wa_look.py): upper wing surface, underwing, body, head and neck with the ruff, head strip, eye, feet, soles.
The white panel (secondaries and greater coverts) is placed on the upper wing by chord position: for every span
position |x| the texel's place between the wing's leading (front) and trailing edge.

    python scenes/hz_r8_wa_andean_condor.py      -> out/hz_r8_wa_andean_condor/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='andean_condor', art='ART_DEF_UNIT_VULTURE', donor_rel='Art/Units/Animals/Vulture',
           nifs=[('Vulture.nif', 'hz_andean_condor.nif')],
           textures={'VultureKing_Adult_F.dds': ('hz_andean_condor.dds', 4)},
           focus=((0.0, -0.3, 1.0), 26.0), terrain='rocky')

BLACK = (34, 34, 37)
UNDER = (46, 45, 47)
WHITE = (242, 242, 238)
NECK = (128, 88, 84)
HEAD = (96, 74, 72)
BILL = (60, 58, 58)
IVORY = (214, 206, 186)

PROBES = {'head': (108, 100), 'body': (96, 50), 'wing_up': (40, 40), 'feet': (61, 56), 'strip': (122, 16),
          'soles': (107, 12), 'wing_down': (40, 110), 'eye': (46, 65), 'tail': (119, 67)}


def chord(P, mask, bins=48):
    """Per span bin (|x|) the fraction of a texel between the leading (min y) and trailing (max y) edge of mask."""
    ax, y = P[..., 0], P[..., 1]
    m = mask > 0.5
    lo_x, hi_x = ax[m].min(), ax[m].max()
    b = np.clip(((ax - lo_x) / max(hi_x - lo_x, 1e-9) * bins).astype(int), 0, bins - 1)
    ymin = np.full(bins, np.nan)
    ymax = np.full(bins, np.nan)
    for i in range(bins):
        sel = m & (b == i)
        if sel.any():
            ymin[i], ymax[i] = np.percentile(y[sel], 2), np.percentile(y[sel], 98)
    idx = np.arange(bins)
    ok = ~np.isnan(ymin)
    ymin = np.interp(idx, idx[ok], ymin[ok])
    ymax = np.interp(idx, idx[ok], ymax[ok])
    return np.clip((y - ymin[b]) / np.maximum(ymax[b] - ymin[b], 1e-6), 0, 1), (ax - lo_x) / max(hi_x - lo_x, 1e-9)


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k + k // 2, y * k + k // 2)) for r, (x, y) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    P, N = A['P'], A['N']
    z = P[..., 2]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=1.5 * k, ref_mask=(isl == role['wing_up']), detail_pow=0.85,
                                 detail_clip=(0.5, 1.7))
    col = np.zeros(src.shape)
    col[:] = C.rgb(BLACK)
    col = C.lay(col, C.rgb(UNDER), I['wing_down'])
    # the white panel of the upper wing: inner and middle wing, rear two thirds of the chord
    c, span = chord(P, I['wing_up'])
    ax = P[..., 0]
    panel = I['wing_up'] * C.smooth(0.22, 0.36, c) * C.smooth(0.28, 0.40, ax) * C.smooth(1.15, 1.0, ax)
    col = C.lay(col, C.rgb(WHITE), panel)
    # head and neck: the donor's white ruff stays white, the bare neck dull red, the head greyer
    sat = src.max(-1) - src.min(-1)
    ruff = I['head'] * C.smooth(0.55, 0.75, L) * C.smooth(0.20, 0.10, sat)
    col = C.lay(col, C.rgb(NECK), I['head'] + I['strip'])
    col = C.lay(col, C.rgb(HEAD), (I['head'] + I['strip']) * C.smooth(1.05, 1.18, z))
    col = C.lay(col, C.rgb(WHITE), ruff)
    shade = (broad ** (0.6 - 0.45 * panel)) * (detail ** (1 - 0.4 * panel))
    shaded = col * shade[..., None]
    # feet grey as the donor's; eye as the donor painted it
    shaded = C.lay(shaded, src * 0.85, I['feet'] + I['soles'])
    shaded = C.lay(shaded, src, I['eye'])
    # the hooked bill: dark with an ivory tip (the front-most part of the head)
    bill = (I['head'] + I['strip']) * C.smooth(-0.46, -0.52, P[..., 1]) * C.smooth(1.15, 1.05, z)
    shaded = C.lay(shaded, C.rgb(BILL) * (0.7 + 0.6 * L[..., None]), bill)
    shaded = C.lay(shaded, C.rgb(IVORY), bill * C.smooth(-0.53, -0.56, P[..., 1]))
    return np.clip(shaded, 0, 1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
