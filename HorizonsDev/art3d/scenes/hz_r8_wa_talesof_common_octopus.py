# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_talesof_common_octopus (reskin of ART_DEF_UNIT_TALESOF_KRAKEN): the "Tales of" card of the
common octopus.

Brief (art_WA.tsv): the donor's 'Tales of' card, repainted: an octopus coiled around a clay amphora on a sandy sea
floor, painted like the octopus on a Minoan jar, brown on cream.

Donor: Art/Interface/Buttons/Units/talesof_giantsquid.nif (the same camera-facing card quad as the humpback's) with
talesof_giantsquid.dds (64 x 64 DXT3, no mip levels; the alpha half of every block - the scroll's cut-out outline - is
kept byte for byte). The squid picture is replaced: the picture area is refilled with the scroll's own clean parchment
and the scene is drawn by code at 8 x and box-filtered down, in the manner of Minoan Marine Style pottery: a dark brown
octopus with a rounded body and staring eyes, its eight arms coiling round a terracotta amphora and ending in spirals,
on a band of sandy floor. At 64 px the scene reads as shapes, not details.

    python scenes/hz_r8_wa_talesof_common_octopus.py      -> out/hz_r8_wa_talesof_common_octopus/
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402
from hz_r8_wa_talesof_sperm_whale import parchment   # noqa: E402  (the same refill, one place)

CFG = dict(key='talesof_common_octopus', art='ART_DEF_UNIT_TALESOF_KRAKEN', donor_rel='Art/Interface/Buttons/Units',
           nifs=[('talesof_giantsquid.nif', 'hz_talesof_common_octopus.nif')],
           textures={'talesof_giantsquid.dds': ('hz_talesof_common_octopus.dds', 8)}, terrain='coast')

INK = (66, 36, 20)
OCTO = (92, 50, 26)
JAR = (178, 96, 52)
JAR_DARK = (128, 64, 34)
SAND = (214, 192, 140)
SAND_DOT = (170, 140, 92)
CREAM = (236, 224, 190)


def spiral_arm(d, pts, s, width0, curl, turns=1.3):
    """An arm along the polyline pts, thinning to the tip, ending in a spiral curl (Marine Style)."""
    path = list(pts)
    x, y = path[-1]
    px, py = path[-2]
    ang = math.atan2(y - py, x - px)
    r0 = 2.2 * s
    for i in range(1, 16):
        t = i / 15.0
        a = ang + curl * t * turns * 2 * math.pi
        r = r0 * (1 - 0.8 * t)
        x, y = x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55
        path.append((x, y))
    n = len(path)
    for i in range(n - 1):
        w = max(1, int(width0 * (1 - i / float(n)) + 0.5))
        d.line([path[i], path[i + 1]], fill=OCTO + (255,), width=w)


def draw_scene(W, k):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = k
    # sandy floor
    d.rectangle([7 * s, 45 * s, 57 * s, 51 * s], fill=SAND + (255,))
    rng = np.random.default_rng(4)
    for _ in range(60):
        x, y = rng.uniform(8, 56) * s, rng.uniform(45.5, 50.5) * s
        d.ellipse([x - 0.35 * s, y - 0.35 * s, x + 0.35 * s, y + 0.35 * s], fill=SAND_DOT + (255,))
    # the amphora, standing in the sand: body, neck, rim, two handles
    cx = 33 * s
    body = [(cx - 6 * s, 30 * s), (cx + 6 * s, 30 * s), (cx + 7 * s, 36 * s), (cx + 4.5 * s, 44 * s),
            (cx + 1.2 * s, 48 * s), (cx - 1.2 * s, 48 * s), (cx - 4.5 * s, 44 * s), (cx - 7 * s, 36 * s)]
    d.polygon(body, fill=JAR + (255,), outline=INK + (255,))
    d.rectangle([cx - 2.5 * s, 24 * s, cx + 2.5 * s, 30 * s], fill=JAR + (255,), outline=INK + (255,))
    d.rectangle([cx - 3.5 * s, 22.5 * s, cx + 3.5 * s, 24.5 * s], fill=JAR_DARK + (255,), outline=INK + (255,))
    for sgn in (-1, 1):
        d.arc([cx + sgn * 2 * s - (3 * s if sgn > 0 else 0), 24 * s, cx + sgn * 2 * s + (0 if sgn > 0 else 3 * s) +
               (3 * s if sgn > 0 else 0), 31 * s], 0, 360, fill=INK + (255,), width=max(1, int(0.8 * s)))
    d.line([(cx - 6 * s, 37 * s), (cx + 6 * s, 37 * s)], fill=JAR_DARK + (255,), width=max(1, int(0.6 * s)))
    # the octopus: rounded body leaning over the jar's shoulder, eyes, arms coiling round the jar and out in spirals
    ox, oy = cx - 6.5 * s, 19 * s
    d.ellipse([ox - 6 * s, oy - 6 * s, ox + 5 * s, oy + 4 * s], fill=OCTO + (255,), outline=INK + (255,))
    for ex in (-2.2, 1.6):
        d.ellipse([ox + (ex - 1.2) * s, oy + 1.2 * s, ox + (ex + 1.2) * s, oy + 3.4 * s], fill=CREAM + (255,))
        d.ellipse([ox + (ex - 0.5) * s, oy + 1.8 * s, ox + (ex + 0.5) * s, oy + 2.8 * s], fill=(20, 14, 10, 255))
    base = (ox, oy + 4 * s)
    arms = [
        ([base, (cx - 4 * s, 32 * s), (cx + 5 * s, 35 * s), (cx + 8 * s, 31 * s)], 2.0, 1),     # round the jar
        ([base, (cx - 3 * s, 38 * s), (cx + 6 * s, 41 * s), (cx + 10 * s, 39 * s)], 1.8, -1),
        ([base, (ox - 6 * s, oy + 8 * s), (ox - 10 * s, oy + 14 * s), (ox - 12 * s, oy + 20 * s)], 1.8, 1),
        ([base, (ox - 3 * s, oy + 12 * s), (ox - 6 * s, oy + 20 * s), (ox - 4 * s, oy + 25 * s)], 1.6, -1),
        ([base, (ox - 8 * s, oy + 3 * s), (ox - 13 * s, oy + 1 * s), (ox - 15 * s, oy - 3 * s)], 1.6, 1),
        ([base, (cx, 26 * s), (cx + 7 * s, 24 * s), (cx + 12 * s, 21 * s)], 1.7, -1),
        ([base, (cx - 1 * s, 43 * s), (cx + 9 * s, 46 * s), (cx + 15 * s, 44 * s)], 1.6, 1),
        ([base, (ox + 2 * s, oy + 14 * s), (ox + 1 * s, oy + 24 * s), (ox + 5 * s, oy + 28 * s)], 1.5, -1),
    ]
    for pts, w, curl in arms:
        spiral_arm(d, pts, s, w * s, curl)
    return im


def paint(tex, ctx):
    k = ctx['k']
    W = ctx['w'] * k
    card = C.upsample(ctx['donor'], (W, W))
    rgba = np.concatenate([card, C.upsample_alpha(ctx['donor'], (W, W))[..., None]], -1)
    yy, xx = np.mgrid[0:W, 0:W]
    inside = (xx >= 6 * k) & (xx < 59 * k) & (yy >= 12 * k) & (yy < 52 * k)
    parch = (card[..., 0] > 0.70) & (card[..., 1] > 0.62) & (C.luminance(card) > 0.6)
    animal = (C.gblur((inside & ~parch).astype(float), 1.0 * k) > 0.15) & inside
    clean = inside & parch & ~animal
    base = parchment(rgba, animal, clean, k)
    layer = np.asarray(draw_scene(W, k).filter(ImageFilter.GaussianBlur(0.35 * k)), np.float64) / 255.0
    a = layer[..., 3:4]
    rgb = base * (1 - a) + layer[..., :3] * a
    return np.clip(rgb, 0, 1)        # RGB: the donor's alpha blocks (the scroll's cut-out) are kept


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
