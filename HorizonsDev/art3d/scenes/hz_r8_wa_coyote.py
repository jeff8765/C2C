# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_coyote (reskin of ART_DEF_UNIT_WOLF): the grey wolf repainted as a coyote.

Brief (art_WA.tsv): grizzled buff-grey back with a darker saddle, rusty-tawny legs, ears and muzzle, pale throat and
belly, bushy tail with a black tip (the model is scaled down to 0.85 - already in WA's art define, fScale 0.425).

Donor: vanilla Art/Units/Wolf/Wolf.nif + Wolf_FX.nif (564 + 40 triangles, own Wolf.kfm, kept), textures Wolf.dds
(128 DXT1, 8 mips: body pelt below, head top right, neck strip left, tail strip along the top, paws / soles / mouth
parts) and wolf_alpha.dds (64 DXT3, 7 mips: the alpha-cut fur fringe of the neck, "Wolf Mane"; its alpha is kept byte
for byte). The wolf's own grey fur strokes are the shading.

    python scenes/hz_r8_wa_coyote.py      -> out/hz_r8_wa_coyote/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='coyote', art='ART_DEF_UNIT_WOLF', donor_rel='Art/Units/Wolf',
           nifs=[('Wolf.nif', 'hz_coyote.nif'), ('Wolf_FX.nif', 'hz_coyote_fx.nif')],
           textures={'Wolf.dds': ('hz_coyote.dds', 4), 'wolf_alpha.dds': ('hz_coyote_alpha.dds', 4)},
           focus=((0.0, -36.0, 44.0), 18.0), terrain='plains')

BUFF = (190, 162, 122)
GRIZZLE = (160, 142, 114)
SADDLE = (112, 98, 84)
RUST = (178, 118, 70)
CREAM = (230, 219, 198)
TIP = (34, 29, 25)
DARK = (40, 33, 28)

PROBES = {'body': (64, 100), 'head': (92, 40), 'neck': (18, 30), 'jaw': (50, 30), 'tail_a': (58, 7),
          'tail_b': (90, 7), 'tail_c': (116, 7), 'paws_rear': (118, 80), 'paws_front': (8, 80),
          'soles_front': (8, 103), 'soles_rear': (118, 103)}
MOUTH = [(46, 59), (40, 48), (104, 88), (22, 93), (45, 48)]


def grizzle(P, seed):
    return C.smooth(0.58, 0.72, C.fbm3(P, 1 / 1.4, 2, seed)) * 0.55


def paint_body(ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    isl = A['island']
    pr = dict((r, (x * k + k // 2, y * k + k // 2)) for r, (x, y) in PROBES.items())
    role = C.island_of(A, pr)
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    mouth_ids = set(int(isl[y * k + k // 2, x * k + k // 2]) for x, y in MOUTH) - {-1} - set(role.values())
    mouth = np.isin(isl, list(mouth_ids)).astype(np.float64)
    P, N, inward = A['P'], A['N'], A['inward']
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=2.0 * k, ref_mask=(isl == role['body']), detail_pow=0.75,
                                 detail_clip=(0.55, 1.55))
    body, head, neck = I['body'], I['head'], I['neck']
    tail = I['tail_a'] + I['tail_b'] + I['tail_c']
    up = C.smooth(-0.15, 0.35, N[..., 2])
    col = np.zeros(src.shape)
    col[:] = C.rgb(BUFF)
    # back: grizzled grey-buff, darker saddle over shoulders and back
    back = C.smooth(9.0, 3.0, ax) * C.smooth(36.0, 44.0, z)
    col = C.lay(col, C.rgb(GRIZZLE), (body + neck * up) * C.smooth(30.0, 40.0, z))
    col = C.lay(col, C.rgb(SADDLE), body * back * C.smooth(-30.0, -22.0, y) * C.smooth(26.0, 16.0, y) * 0.8)
    col = C.lay(col, C.rgb(DARK), (body + neck * up + tail * up) * grizzle(P, 3) * C.smooth(34.0, 42.0, z))
    # legs rusty-tawny outside, pale inside; belly and throat pale
    legs = body * C.smooth(24.0, 18.0, z)
    col = C.lay(col, C.rgb(RUST), legs * C.smooth(0.2, -0.2, inward) * 0.75)
    col = C.lay(col, C.rgb(CREAM), legs * C.smooth(0.25, 0.6, inward) * 0.8)
    belly = body * C.smooth(-0.05, -0.55, N[..., 2]) * C.smooth(36.0, 26.0, z)
    col = C.lay(col, C.rgb(CREAM), belly)
    col = C.lay(col, C.rgb(CREAM), neck * C.smooth(0.05, -0.35, N[..., 2]))
    col = C.lay(col, C.rgb(CREAM), body * C.smooth(-22.0, -30.0, y) * C.smooth(0.2, -0.3, N[..., 2]) * 0.8)
    # head: grizzled crown, rusty muzzle top and ears, pale lips, cheeks and chin
    col = C.lay(col, C.rgb(GRIZZLE), head * C.smooth(44.0, 48.0, z))
    col = C.lay(col, C.rgb(RUST), head * C.smooth(-38.0, -42.0, y) * C.smooth(41.5, 43.5, z) * C.smooth(3.5, 1.5, ax) * 0.8)
    col = C.lay(col, C.rgb(RUST), head * C.smooth(49.0, 52.0, z) * 0.7)
    col = C.lay(col, C.rgb(CREAM), head * C.smooth(41.0, 38.5, z) * 0.85)
    col = C.lay(col, C.rgb(CREAM), head * C.smooth(5.0, 7.0, ax) * C.smooth(43.0, 40.0, z) * 0.7)
    col = C.lay(col, C.rgb(CREAM), I['jaw'])
    # tail: pale below, black tip
    col = C.lay(col, C.rgb(CREAM), tail * C.smooth(0.1, -0.4, N[..., 2]) * 0.6)
    col = C.lay(col, C.rgb(TIP), tail * C.smooth(49.5, 52.0, y))
    paws = I['paws_rear'] + I['paws_front']
    col = C.lay(col, C.rgb((196, 168, 128)), paws * 0.8)
    pale = np.clip(belly + I['jaw'] + neck * (1 - up), 0, 1)
    shaded = col * (broad ** (1 - 0.5 * pale))[..., None] * detail[..., None]
    soles = I['soles_front'] + I['soles_rear']
    shaded = C.lay(shaded, C.rgb((96, 82, 70)) * (0.7 + 0.6 * L[..., None]), soles)
    # the donor's strong darks on the head (eye rims, nose, lips) stay dark; eyes and mouth parts as painted
    Lb = C.masked_blur(L, cov, 2.0 * k)
    dark = C.smooth(0.55, 0.30, (L + 0.02) / (Lb + 0.02)) * C.smooth(0.25, 0.12, L)
    shaded = C.lay(shaded, C.rgb(DARK) * (0.6 + 1.2 * L[..., None]), head * dark)
    shaded = C.lay(shaded, C.rgb(DARK) * (0.7 + 0.8 * L[..., None]),
                   head * C.smooth(-44.5, -46.0, y) * C.smooth(0.34, 0.22, L))     # the black nose leather
    eye = head * C.blob(P, (4.2, -38.0, 47.0), (1.6, 1.6, 1.0), soft=0.4) * C.smooth(0.30, 0.45, L)   # pale iris
    shaded = C.lay(shaded, np.clip(src * np.array([1.08, 1.0, 0.78]), 0, 1), eye)   # the wolf's iris, more amber
    shaded = C.lay(shaded, src, mouth)
    return np.clip(shaded, 0, 1)


def paint_mane(ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=1.5 * k, detail_pow=0.8, detail_clip=(0.5, 1.6))
    P = A['P']
    col = np.zeros(src.shape)
    col[:] = C.rgb(GRIZZLE)
    col = C.lay(col, C.rgb(BUFF), C.smooth(36.0, 30.0, P[..., 2]) * 0.6)
    col = C.lay(col, C.rgb(DARK), grizzle(P, 5))
    return np.clip(col * broad[..., None] * detail[..., None], 0, 1)


def paint(tex, ctx):
    return paint_mane(ctx) if tex == 'wolf_alpha.dds' else paint_body(ctx)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
