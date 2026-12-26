# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_puma (reskin of ART_DEF_UNIT_PANTHER): the black panther repainted as a puma.

Brief (art_WA.tsv): plain unspotted tawny to greyish-brown coat, cream-white chin, throat and belly, black-brown tail
tip, dark patches at the base of the whiskers and on the backs of the ears.

Donor: vanilla Art/Units/Panther/Panther.nif + Panther_FX.nif (skinned, 480 triangles, bones "LionBip ..."), texture
Panther_Black.dds 128 x 128 DXT1, 8 mip levels; animations Art/Units/Panther/Panther.kfm (left where it is - the art
define keeps naming it, as the live ART_DEF_UNIT_JAGUAR does with its own copy of the panther model).
Painted on the donor's own layout (studied with hz_r8_wa_look.py: the head as a frontal map top left, tail strip along
the top, paws, soles, ears, mouth parts, the body as a flat pelt with the legs at its corners). Every colour rule is a
function of the texel's position on the bind-pose model (x folded to |x|: the coat is symmetric) and its normal; the
donor's luminance gives the fur strokes and the painted form shading (texkit-style colour * broad * detail).

    python scenes/hz_r8_wa_puma.py         -> out/hz_r8_wa_puma/ (hz_puma.nif, hz_puma_fx.nif, hz_puma.dds + png,
                                              report.txt, sheet_puma.png, head_puma.png)
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402
import texkit as tk                  # noqa: E402

KEY = 'puma'
NAME = 'hz_puma'
ART = 'ART_DEF_UNIT_PANTHER'
DONOR = os.path.join(C.DONORS, ART)
OUT = os.path.join(C.OUT, 'hz_r8_wa_' + KEY)
NIFS = [('Panther.nif', NAME + '.nif'), ('Panther_FX.nif', NAME + '_fx.nif')]
TEX = {'Panther_Black.dds': NAME + '.dds'}
FSCALE = 0.5                          # the donor art define's fScale (WA keeps it for the puma)
WORK = 512                            # painting resolution (4 x the donor's 128)

# colours (sRGB 0..255)
TAWNY = (178, 134, 90)
TAWNY_DARK = (146, 104, 66)           # along the spine
TAWNY_LIGHT = (196, 156, 112)         # lower flanks, legs
CROWN = (160, 124, 92)                # forehead and crown, a little greyer
CREAM = (228, 216, 194)               # throat, chest, belly, insides of the legs
WHITE = (236, 230, 218)               # muzzle, chin
BLACK = (42, 32, 26)                  # whisker spots, tail tip, ear backs, lip line
NOSE = (168, 110, 96)
IVORY = (226, 218, 200)               # claws
PAD = (74, 60, 54)                    # soles

# probes (texel coordinates in the 128 x 128 donor texture) naming the UV islands of the panther's layout
PROBES = {'body': (64, 90), 'head': (31, 15), 'jaw': (15, 46), 'tail': (90, 4), 'paws_rear': (85, 25),
          'paws_front': (110, 25), 'soles_front': (11, 80), 'soles_rear': (11, 97), 'ear_a': (121, 47),
          'ear_b': (105, 44), 'teeth_up': (68, 30), 'teeth_low': (11, 108), 'tongue': (117, 82),
          'palate': (117, 103)}


def paint(A, src):
    k = WORK // 128
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k + k // 2, y * k + k // 2)) for r, (x, y) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    P, N, inward = A['P'], A['N'], A['inward']
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=2.0 * k, ref_mask=(isl == role['body']))
    var = C.fbm3(P, 1 / 9.0, 3, seed=11) - 0.5          # gentle unevenness of the coat in 3D (no seams)

    col = np.zeros(src.shape)
    col[:] = C.rgb(TAWNY)
    # body: darker along the spine, lighter low on the flanks and on the legs
    col = C.lay(col, C.rgb(TAWNY_DARK), C.smooth(6.5, 1.5, ax) * C.smooth(36.0, 42.0, z) * 0.75)
    col = C.lay(col, C.rgb(TAWNY_LIGHT), C.smooth(30.0, 20.0, z) * 0.55)
    col = col * (1 + 0.10 * var)[..., None]
    # underside: belly and chest (normals pointing down), throat; insides of the legs
    belly = C.smooth(-0.05, -0.60, N[..., 2]) * C.smooth(38.0, 28.0, z)
    throat = C.smooth(-24.0, -36.0, y) * C.smooth(0.35, -0.25, N[..., 2]) * C.smooth(-0.1, -0.55, N[..., 1]) * \
        C.smooth(38.0, 32.0, z)
    legs_in = C.smooth(0.35, 0.70, inward) * C.smooth(22.0, 14.0, z)
    under = np.maximum(np.maximum(belly * 0.9, throat), legs_in * 0.7) * I['body']
    col = C.lay(col, C.rgb(CREAM), under)
    # head (frontal map): greyer crown, white muzzle and chin, whisker spots, nose, pale eye patches, nose-side lines
    head = I['head']
    col = C.lay(col, C.rgb(CROWN), head * C.smooth(37.5, 40.5, z) * 0.8)
    muzzle = C.smooth(-50.0, -51.8, y) * C.smooth(35.4, 34.2, z)
    col = C.lay(col, C.rgb(WHITE), head * muzzle)
    cheek = C.smooth(35.0, 33.0, z) * C.smooth(-46.0, -49.0, y)
    col = C.lay(col, C.rgb(CREAM), head * cheek * 0.85)
    col = C.lay(col, C.rgb(CREAM), head * (C.blob(P, (3.6, -49.6, 41.3), (1.5, 1.6, 0.9)) +
                                         C.blob(P, (3.4, -50.4, 37.4), (1.7, 1.6, 0.9))) * 0.85)
    col = C.lay(col, C.rgb((118, 84, 58)), head * C.capsule(P, (2.1, -51.0, 38.4), (2.6, -53.0, 35.2), 0.5) * 0.5)
    col = C.lay(col, C.rgb(NOSE), head * C.blob(P, (0.0, -54.7, 35.0), (1.4, 1.3, 0.9)))
    col = C.lay(col, C.rgb(BLACK), head * C.blob(P, (2.9, -52.0, 33.6), (1.0, 1.5, 0.75)))
    # lower jaw: white chin, cream throat
    col = C.lay(col, C.rgb(WHITE), I['jaw'] * C.smooth(-42.0, -46.0, y))
    col = C.lay(col, C.rgb(CREAM), I['jaw'] * C.smooth(-46.0, -42.0, y))
    # ears: island ear_b is the BACK of the ear (normals face backward): black-brown above a tawny base; island
    # ear_a is the front and rim: pale inner ear where it faces forward, dark tip
    col = C.lay(col, C.rgb(BLACK), I['ear_b'] * C.smooth(41.0, 42.3, z))
    col = C.lay(col, C.rgb(CREAM), I['ear_a'] * C.smooth(-0.1, -0.45, N[..., 1]) * 0.8)
    col = C.lay(col, C.rgb(BLACK), I['ear_a'] * C.smooth(42.8, 43.6, z) * 0.7)
    # tail: black-brown tip (the last eighth or so of its length)
    col = C.lay(col, C.rgb(BLACK), I['tail'] * C.smooth(12.5, 9.5, z))
    # paws: tawny-light; claws ivory
    paws = I['paws_rear'] + I['paws_front']
    col = C.lay(col, C.rgb(TAWNY_LIGHT), paws * 0.7)
    # the donor painted its underside darker for form; on a cream belly that reads as dirt: weaken it there
    pale = np.clip(under + I['jaw'] + head * muzzle, 0, 1)
    shaded = col * (broad ** (1 - 0.6 * pale))[..., None] * detail[..., None]
    # things painted flat (their own shading comes from the donor below)
    claws = paws * C.smooth(0.50, 0.65, L)
    shaded = C.lay(shaded, C.rgb(IVORY) * (0.75 + 0.35 * L[..., None]), claws)
    soles = I['soles_front'] + I['soles_rear']
    shaded = C.lay(shaded, C.rgb(PAD) * (0.55 + 0.9 * L[..., None]), soles)
    # the donor's strong dark lines on the head (eye rims, lip line, nostrils): keep them dark
    Lb = C.masked_blur(L, cov, 2.0 * k)
    dark = C.smooth(0.55, 0.30, (L + 0.02) / (Lb + 0.02)) * C.smooth(0.20, 0.10, L)
    shaded = C.lay(shaded, C.rgb(BLACK) * (0.6 + 1.5 * L[..., None]), (head + I['jaw']) * dark)
    # eyes: the donor's own yellow iris and pupil
    eye = head * C.smooth(0.25, 0.40, src[..., 0] - src[..., 2]) * C.smooth(0.45, 0.6, src[..., 0]) * \
        C.blob(P, (3.35, -50.4, 39.3), (2.4, 2.2, 1.6), soft=0.3)
    shaded = C.lay(shaded, src, eye)
    # mouth parts as the donor painted them
    mouth = I['teeth_up'] + I['teeth_low'] + I['tongue'] + I['palate']
    shaded = C.lay(shaded, src, mouth)
    return np.clip(shaded, 0, 1)


def build():
    os.makedirs(OUT, exist_ok=True)
    shapes = C.donor_shapes(os.path.join(DONOR, NIFS[0][0]))
    donor_tex = tk.load_dds(os.path.join(DONOR, 'Panther_Black.dds'))
    src = C.upsample(donor_tex, WORK)
    A = C.texel_atlas(shapes, WORK, ss=2)
    img = paint(A, src)
    img = C.bleed(np.concatenate([img, np.ones(img.shape[:2] + (1,))], -1), A['cov'] > 0, 24)[..., :3]
    small = C.downsample(img, 128, 128)
    spec = dict(key=KEY, art=ART, donor_rel='Art/Units/Panther', donor_dir=DONOR, nifs=NIFS,
                external={'Panther_Black.dds': (NAME + '.dds', small, 'donor')},
                notes=['painted at %d x %d from the donor texture (bicubic), box-filtered to 128' % (WORK, WORK)])
    rep = C.build_reskin(spec, OUT)
    print('\n'.join(rep))
    jag = os.path.join(C.DONORS, 'ART_DEF_UNIT_JAGUAR', 'Panther.nif')
    items = [(os.path.join(DONOR, 'Panther.nif'), FSCALE, 'donor: panther'),
             (os.path.join(OUT, NAME + '.nif'), FSCALE, 'PUMA (hz_puma.nif)'),
             (os.path.join(OUT, NAME + '_fx.nif'), FSCALE, 'puma shader model (hz_puma_fx.nif)'),
             (jag, FSCALE, 'live re-skin: jaguar')]
    print(C.turntable(items, os.path.join(OUT, 'sheet_' + KEY + '.png'), title='hz_puma at fScale %g' % FSCALE,
                      terrain='plains'))
    print(C.turntable(items[:2], os.path.join(OUT, 'head_' + KEY + '.png'), title='hz_puma head close-up',
                      views=('front', 'side', 'three_quarter', 'below'), game=False, cell=(300, 240),
                      focus=((0.0, -46.0, 37.0), 24.0)))


if __name__ == '__main__':
    build()
