# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_dodo (reskin of ART_DEF_UNIT_TURKEY): the displaying wild turkey repainted as a dodo.

Brief (art_WA.tsv): blue-grey plumage, a tuft of curly whitish tail feathers, tiny greyish wings, a large hooked bill
pale with a dark tip, yellow legs; no red wattles or bare red skin.

Donor: Art/Units/Animals/Turkey/Turkey.nif (one 2,000-triangle shape, double-sided, ALPHA-TESTED: NiAlphaProperty
test GREATER 120), texture TurkeyWild_Adult_M.dds (128 DXT1 with 1-bit alpha, 8 mips). Because the whole bird is
alpha-tested, the texture can take away what a dodo does not have: the upright display fan is cut down to a small tuft
at the rump and the spread wings to short stubs at the body (transparent texels; the encoder writes DXT1 punch-through
blocks). What it cannot change: the turkey's slim neck and small head. The beak and the snood hanging from it read as a
hooked bill from the side, so both are painted as the dodo's pale bill with a dark hook.

    python scenes/hz_r8_wa_dodo.py      -> out/hz_r8_wa_dodo/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='dodo', art='ART_DEF_UNIT_TURKEY', donor_rel='Art/Units/Animals/Turkey',
           nifs=[('Turkey.nif', 'hz_dodo.nif')],
           textures={'TurkeyWild_Adult_M.dds': ('hz_dodo.dds', 4)},
           focus=((0.0, -0.30, 0.75), 16.0), terrain='lush')

GREY = (116, 122, 134)
GREY_DARK = (96, 102, 114)
GREY_PALE = (146, 150, 160)
TUFT = (228, 224, 214)
BILL = (198, 194, 150)
HOOK = (52, 48, 42)
SKIN = (196, 193, 184)
YELLOW = (214, 182, 74)

PROBES = {'body': (60, 40), 'legs': (14, 42), 'feet': (118, 119), 'soles': (119, 104), 'wing': (90, 95),
          'wing_edge': (118, 25), 'snood': (3, 14), 'eyepiece': (42, 8), 'fan': (30, 92), 'fan_b': (16, 110),
          'wing_under': (47, 78)}


def paint(tex, ctx):
    A, src, k = ctx['A'], ctx['src'], ctx['k']
    isl = A['island']
    role = C.island_of(A, dict((r, (x * k + k // 2, y * k + k // 2)) for r, (x, y) in PROBES.items()))
    I = dict((r, (isl == i).astype(np.float64)) for r, i in role.items())
    rump = np.isin(isl, [i for i in np.unique(isl) if i >= 0 and i not in role.values()]).astype(np.float64)
    P, N = A['P'], A['N']
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    cov = A['cov'] > 0
    detail, broad, L = C.shading(src, cov, sigma=1.5 * k, ref_mask=(isl == role['body']), detail_pow=0.7)
    noise = C.fbm3(P, 1 / 0.05, 2, seed=3) - 0.5
    body = I['body']
    head = (body + I['snood'] + I['eyepiece']) * C.smooth(-0.27, -0.31, y) * C.smooth(0.58, 0.64, z)
    col = np.zeros(src.shape)
    col[:] = C.rgb(GREY)
    col = C.lay(col, C.rgb(GREY_DARK), body * C.smooth(0.80, 0.92, z) * (1 - head))
    col = C.lay(col, C.rgb(GREY_PALE), body * C.smooth(-0.1, -0.5, N[..., 1]) * C.smooth(0.85, 0.7, z) * (1 - head))
    col = C.lay(col, C.rgb(GREY_PALE), body * C.smooth(0.0, -0.5, N[..., 2]) * 0.6)
    # head: grey feathers (no red), bare pale face round the eye, pale bill with a dark hooked tip
    col = C.lay(col, C.rgb(GREY), head)
    face = head * C.blob(P, (0.02, -0.41, 0.84), (0.06, 0.05, 0.045), soft=0.5)
    col = C.lay(col, C.rgb(SKIN), face)
    bill = (head + I['snood']) * C.smooth(-0.440, -0.452, y)
    col = C.lay(col, C.rgb(BILL), np.clip(bill, 0, 1))
    hook = np.clip(bill, 0, 1) * np.maximum(C.smooth(-0.488, -0.498, y), C.smooth(0.775, 0.765, z) *
                                            C.smooth(-0.47, -0.48, y))
    col = C.lay(col, C.rgb(HOOK), hook)
    # wings: grey; tail tuft and rump coverts whitish and curly
    col = C.lay(col, C.rgb(GREY_PALE), I['wing'] + I['wing_edge'] + I['wing_under'])
    curl = 0.5 + 0.5 * np.sin(np.hypot(ax * 60, (z - 0.6) * 60) + 6 * C.fbm3(P, 1 / 0.04, 2, seed=8))
    tuftzone = I['fan'] + I['fan_b'] + rump
    col = C.lay(col, C.rgb(TUFT) * (0.82 + 0.18 * curl[..., None]), tuftzone)
    legs = I['legs'] + I['feet'] + I['soles']
    col = C.lay(col, C.rgb(YELLOW), legs)
    pale = np.clip(bill + face + tuftzone, 0, 1)
    shaded = col * (broad ** (0.8 - 0.6 * pale))[..., None] * (detail ** (1 - 0.5 * pale))[..., None]
    # the eye stays the donor's dark eye
    eye = head * C.blob(P, (0.03, -0.415, 0.85), (0.03, 0.025, 0.022), soft=0.4) * C.smooth(0.25, 0.12, L)
    shaded = C.lay(shaded, C.rgb((22, 20, 18)), eye)
    # ---- alpha: the donor's feather edges, minus the display fan (a small tuft is left) and the spread wings
    alpha = ctx['alpha'].copy()
    wing_cut = (I['wing'] + I['wing_under']) * C.smooth(0.33, 0.36, ax + 0.03 * noise) + I['wing_edge']
    wing_cut = np.maximum(wing_cut, C.smooth(0.35, 0.38, ax))        # anything beyond the body's width
    fan_keep = C.smooth(1.15, 0.85, np.hypot(ax / 0.13, (z - 0.60) / 0.13) + 0.25 * noise)
    fan_cut = (I['fan'] + I['fan_b']) * (1 - fan_keep)
    alpha = alpha * (1 - np.clip(wing_cut + fan_cut, 0, 1))
    return np.concatenate([np.clip(shaded, 0, 1), alpha[..., None]], -1)


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
