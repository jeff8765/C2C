# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_leopard (reskin of ART_DEF_UNIT_JAGUAR): the jaguar repainted as a leopard.

Brief (art_WA.tsv): paler golden-yellow ground colour, smaller and more crowded black rosettes with NO spot inside
them, solid black spots on head and legs, white throat and belly, the tail ringed with black toward a white-tipped end.

Donor: the live jaguar = a byte-identical copy of the vanilla panther model (Art/Units/Animals/Jaguar/Panther.nif +
Panther_FX.nif, 480 triangles, animated by Art/Units/Panther/Panther.kfm) with C2C's jaguar painting under the panther's
texture name (Panther_Black.dds, 128 x 128 DXT1, 8 mips). The jaguar painting is all rosettes, so the fur strokes and
form shading are taken from the same model's own original texture, the vanilla Art/Units/Panther/Panther_Black.dds (same
layout - hz_r8_wa_puma.py studied it); the file written has the jaguar texture's header, size and format, fully
opaque. Rosettes, spots and rings are cellular noise evaluated at each texel's position on the bind-pose model, so the
pattern is continuous across UV seams (x folded to |x|: mirrored left / right like a real coat's symmetry).

    python scenes/hz_r8_wa_leopard.py      -> out/hz_r8_wa_leopard/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='leopard', art='ART_DEF_UNIT_JAGUAR', donor_rel='Art/Units/Animals/Jaguar',
           nifs=[('Panther.nif', 'hz_leopard.nif'), ('Panther_FX.nif', 'hz_leopard_fx.nif')],
           textures={'Panther_Black.dds': ('hz_leopard.dds', 4)},
           shading_from={'Panther_Black.dds': ('ART_DEF_UNIT_PANTHER', 'Panther_Black.dds')},
           focus=((0.0, -40.0, 36.0), 16.0), terrain='plains',
           notes=['shading from the vanilla panther texture of the same model; pattern = 3D cellular noise'])

GOLD = (206, 164, 88)
GOLD_DEEP = (184, 136, 66)
GOLD_PALE = (222, 194, 140)
WHITE = (238, 233, 222)
BLACK = (30, 24, 20)
NOSE = (176, 112, 102)
IVORY = (226, 218, 200)
PAD = (74, 60, 54)

PROBES = {'body': (64, 90), 'head': (31, 15), 'jaw': (15, 46), 'tail': (90, 4), 'paws_rear': (85, 25),
          'paws_front': (110, 25), 'soles_front': (11, 80), 'soles_rear': (11, 97), 'ear_a': (121, 47),
          'ear_b': (105, 44), 'teeth_up': (68, 30), 'teeth_low': (11, 108), 'tongue': (117, 82),
          'palate': (117, 103)}


def rosettes(P, shapes, cell, seed):
    F1, F2, _ = C.surface_worley(P, C.surface_points(shapes, cell, seed))
    d = F1 * (1 + 0.22 * (C.fbm3(P, 1.0 / (0.5 * cell), 2, seed + 5) - 0.5))
    ring = C.smooth(0.12 * cell, 0.19 * cell, d) * C.smooth(0.42 * cell, 0.35 * cell, d)
    gaps = C.smooth(0.26, 0.38, C.fbm3(P, 1.0 / (0.20 * cell), 2, seed + 9))
    ring = ring * gaps * C.smooth(0.0, 0.08 * cell, F2 - F1)
    centre = C.smooth(0.19 * cell, 0.12 * cell, d)
    return ring, centre


def spots(P, shapes, cell, radius, seed):
    F1, F2, _ = C.surface_worley(P, C.surface_points(shapes, cell, seed))
    d = F1 * (1 + 0.35 * (C.fbm3(P, 1.0 / (0.4 * cell), 2, seed + 3) - 0.5))
    return C.smooth(radius * cell * 1.15, radius * cell * 0.85, d)


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k + k // 2, y * k + k // 2)) for r, (x, y) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    P, N, inward = A['P'], A['N'], A['inward']
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=2.0 * k, ref_mask=(isl == role['body']))
    body, head, tail = I['body'], I['head'], I['tail']
    var = C.fbm3(P, 1 / 9.0, 3, seed=21) - 0.5

    col = np.zeros(src.shape)
    col[:] = C.rgb(GOLD)
    col = C.lay(col, C.rgb(GOLD_DEEP), C.smooth(7.0, 2.0, ax) * C.smooth(35.0, 42.0, z) * 0.7)
    col = C.lay(col, C.rgb(GOLD_PALE), C.smooth(30.0, 20.0, z) * 0.6)
    col = col * (1 + 0.08 * var)[..., None]
    belly = C.smooth(0.0, -0.5, N[..., 2]) * C.smooth(38.0, 28.0, z)
    throat = C.smooth(-24.0, -36.0, y) * C.smooth(0.35, -0.25, N[..., 2]) * C.smooth(-0.1, -0.55, N[..., 1]) * \
        C.smooth(38.0, 32.0, z)
    legs_in = C.smooth(0.30, 0.65, inward) * C.smooth(24.0, 14.0, z)
    under = np.maximum(np.maximum(belly, throat), legs_in * 0.85) * body
    col = C.lay(col, C.rgb(WHITE), under)
    # head: pale muzzle and chin, pink nose
    muzzle = C.smooth(-50.0, -51.8, y) * C.smooth(35.4, 34.2, z)
    col = C.lay(col, C.rgb(WHITE), head * muzzle * 0.9)
    col = C.lay(col, C.rgb(GOLD_PALE), head * C.smooth(35.0, 33.0, z) * C.smooth(-46.0, -49.0, y) * 0.8)
    col = C.lay(col, C.rgb(WHITE), I['jaw'])
    col = C.lay(col, C.rgb(NOSE), head * C.blob(P, (0.0, -54.7, 35.0), (1.4, 1.3, 0.9)))
    # tail: parameter along the strip (texel x 124 = root .. 52 = tip in the 128 layout), pale underside
    xt = np.arange(src.shape[1])[None, :] / float(k)
    t = np.clip((124.0 - xt) / 72.0, 0, 1) * np.ones(src.shape[:2])
    col = C.lay(col, C.rgb(WHITE), tail * C.smooth(-0.1, -0.5, N[..., 2]) * 0.8)
    col = C.lay(col, C.rgb(WHITE), tail * C.smooth(0.90, 0.95, t))
    # ---- the pattern
    sh = ctx['shapes']
    ring, centre = rosettes(P, sh, 5.0, 7)
    trunk = body * C.smooth(17.0, 23.0, z) * (1 - under)
    col = C.lay(col, C.rgb((168, 118, 52)), trunk * centre * 0.85)
    pat = trunk * ring
    legs = body * C.smooth(23.0, 17.0, z)
    pat = np.maximum(pat, legs * spots(P, sh, 2.6, 0.30, 11))
    pat = np.maximum(pat, body * under * spots(P, sh, 4.5, 0.25, 13) * 0.9)
    paws = I['paws_rear'] + I['paws_front']
    pat = np.maximum(pat, paws * spots(P, sh, 2.2, 0.24, 17) * 0.8)
    head_sp = head * spots(P, sh, 1.5, 0.30, 19) * (1 - C.smooth(-50.0, -52.0, y) * C.smooth(36.5, 35.0, z)) * \
        (1 - C.blob(P, (0.0, -54.7, 35.0), (2.2, 2.0, 1.5))) * (1 - C.blob(P, (3.35, -50.4, 39.3), (2.0, 1.8, 1.4)))
    pat = np.maximum(pat, head_sp)
    pat = np.maximum(pat, head * spots(P, sh, 0.9, 0.24, 23) * muzzle * 0.7)        # whisker-bed dots
    pat = np.maximum(pat, I['jaw'] * spots(P, sh, 2.0, 0.26, 29) * C.smooth(-44.0, -41.0, y))
    tring = C.smooth(0.20, 0.30, (t * 9.0) % 1.0) * C.smooth(0.62, 0.52, (t * 9.0) % 1.0)
    tail_pat = np.where(t < 0.45, rosettes(P, sh, 3.8, 31)[0] * (1 - C.smooth(-0.1, -0.5, N[..., 2])), tring) * \
        C.smooth(0.92, 0.88, t)
    pat = np.maximum(pat, tail * tail_pat)
    col = C.lay(col, C.rgb(BLACK), pat)
    col = C.lay(col, C.rgb(BLACK), I['ear_b'] * C.smooth(41.0, 42.3, z))
    col = C.lay(col, C.rgb(WHITE), I['ear_a'] * C.smooth(-0.1, -0.45, N[..., 1]) * 0.8)
    pale = np.clip(under + I['jaw'] + head * muzzle, 0, 1)
    shaded = col * (broad ** (1 - 0.6 * pale))[..., None] * detail[..., None]
    claws = paws * C.smooth(0.50, 0.65, L)
    shaded = C.lay(shaded, C.rgb(IVORY) * (0.75 + 0.35 * L[..., None]), claws)
    shaded = C.lay(shaded, C.rgb(PAD) * (0.55 + 0.9 * L[..., None]), I['soles_front'] + I['soles_rear'])
    Lb = C.masked_blur(L, cov, 2.0 * k)
    dark = C.smooth(0.55, 0.30, (L + 0.02) / (Lb + 0.02)) * C.smooth(0.20, 0.10, L)
    shaded = C.lay(shaded, C.rgb(BLACK) * (0.6 + 1.5 * L[..., None]), (head + I['jaw']) * dark)
    eye = head * C.smooth(0.25, 0.40, src[..., 0] - src[..., 2]) * C.smooth(0.45, 0.6, src[..., 0]) * \
        C.blob(P, (3.35, -50.4, 39.3), (2.4, 2.2, 1.6), soft=0.3)
    shaded = C.lay(shaded, src, eye)
    shaded = C.lay(shaded, src, I['teeth_up'] + I['teeth_low'] + I['tongue'] + I['palate'])
    out = np.concatenate([np.clip(shaded, 0, 1), np.ones(src.shape[:2] + (1,))], -1)     # fully opaque
    return out


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
