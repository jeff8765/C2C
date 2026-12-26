# -*- coding: utf-8 -*-
"""Round 8 batch WA, row hz_talesof_sperm_whale (reskin of ART_DEF_UNIT_TALESOF_HUMPBACK_WHALE): the "Tales of" card
of the sperm whale.

Brief (art_WA.tsv): the donor's 'Tales of' card, repainted: a whaleboat with harpooners in a heavy sea beside the square
grey head of a sperm whale, in the browns and blues of an old whaling print.

Donor: Art/Interface/Buttons/Units/talesof_humpback.nif (a camera-facing quad, NiBillboardNode, about 54 units wide -
some 36 px at game zoom) with talesof_humpback.dds (64 x 64 DXT1, 1-bit alpha cutting out the scroll's outline, no mip
levels). The scroll (rolls, parchment, cut-out outline) is the donor's; the humpback picture is replaced: the picture
area is refilled with the scroll's own parchment (its colour field, blurred, with the donor's grain) and the new scene
is drawn by code at 8 x and box-filtered down - a print in brown ink and blue washes: heavy sea in rows of crests, the
whale's square grey head breaking the water on the right with spray, a whaleboat on the left with oarsmen and a
harpooner standing in the bow, his line running to the whale. At 64 px the scene reads as shapes, not details.

    python scenes/hz_r8_wa_talesof_sperm_whale.py      -> out/hz_r8_wa_talesof_sperm_whale/
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

CFG = dict(key='talesof_sperm_whale', art='ART_DEF_UNIT_TALESOF_HUMPBACK_WHALE',
           donor_rel='Art/Interface/Buttons/Units', nifs=[('talesof_humpback.nif', 'hz_talesof_sperm_whale.nif')],
           textures={'talesof_humpback.dds': ('hz_talesof_sperm_whale.dds', 8)}, terrain='sea')

INK = (70, 46, 28)
SEA_DARK = (52, 74, 96)
SEA = (92, 118, 138)
SEA_PALE = (160, 178, 182)
WHALE = (88, 92, 98)
WHALE_DARK = (58, 60, 66)
BOAT = (112, 70, 38)
FOAM = (236, 232, 214)
PIC = (7, 13, 57, 51)          # the picture area of the 64 px card: x0, y0, x1, y1


def parchment(card, animal, clean, k):
    """Refill the animal's texels with parchment: the colour field of the CLEAN parchment texels around them (bright,
    yellowish, inside the picture - not the scroll's frame), blurred over the hole, plus a fine grain of the
    strength the clean parchment has."""
    rgb = card[..., :3]
    base = np.stack([C.masked_blur(rgb[..., c], clean, 5.0 * k) for c in range(3)], -1)
    L = C.luminance(rgb)
    grain = L - C.masked_blur(L, clean, 1.5 * k)
    sd = grain[clean].std()
    W = rgb.shape[0]
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float64)
    n = C.fbm3(np.stack([xx / k, yy / k, np.zeros_like(xx)], -1), 1 / 1.5, 3, 5) - 0.5
    out = np.where(animal[..., None], base + (n * sd / max(n.std(), 1e-6))[..., None], rgb)
    return np.clip(out, 0, 1)


def draw_scene(W, k):
    """The print, drawn on a transparent layer of W x W (8 x the card)."""
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = k                                                         # card px -> layer px
    x0, y0, x1, y1 = [v * s for v in PIC]
    # heavy sea: rows of crests from the horizon (y 30) down, washes of blue with ink crest lines
    horizon = 30 * s
    d.rectangle([x0, horizon, x1, y1], fill=SEA + (255,))
    for row in range(7):
        yy = horizon + 2 * s + row * 3.2 * s
        amp = (1.0 + row * 0.35) * s
        pts = []
        for xx in range(int(x0), int(x1) + 1, 2):
            ph = xx / (5.0 * s) + row * 1.7
            pts.append((xx, yy - amp * abs(math.sin(ph))))
        d.line(pts, fill=(SEA_DARK if row % 2 else SEA_PALE) + (255,), width=max(2, int(0.6 * s)))
        d.line([(p[0], p[1] - 0.5 * s) for p in pts], fill=INK + (200,), width=max(1, int(0.25 * s)))
    # the whale's square head breaking the water on the right, mouth line low, eye far back
    hx0, hy0, hx1, hy1 = 34 * s, 21 * s, 52 * s, 34 * s
    d.rounded_rectangle([hx0, hy0, hx1, hy1], radius=3 * s, fill=WHALE + (255,), outline=INK + (255,), width=s)
    d.line([(hx0 + 1 * s, hy1 - 3 * s), (hx1 - 5 * s, hy1 - 2 * s)], fill=FOAM + (255,), width=max(1, s // 2))
    d.ellipse([hx1 - 6 * s, hy0 + 5 * s, hx1 - 5 * s, hy0 + 6 * s], fill=(20, 20, 22, 255))
    d.rectangle([hx0, hy0 + 8 * s, hx1, hy1], fill=WHALE_DARK + (255,))
    for i in range(6):                                            # wrinkle strokes
        d.line([(hx0 + (3 + 2.4 * i) * s, hy0 + 2 * s), (hx0 + (2 + 2.4 * i) * s, hy0 + 7 * s)], fill=INK + (120,),
               width=max(1, s // 3))
    # spray and foam round the head
    for cx, cy, r in ((hx0 - 1.5 * s, hy1 - 1 * s, 2.2 * s), (hx1 + 1 * s, hy1 - 1.5 * s, 2.0 * s),
                      ((hx0 + hx1) / 2, hy1 + 0.5 * s, 2.6 * s), (hx0 + 3 * s, hy0 - 1.5 * s, 1.6 * s),
                      (hx0 + 5 * s, hy0 - 3.5 * s, 1.2 * s)):
        d.ellipse([cx - r, cy - 0.6 * r, cx + r, cy + 0.6 * r], fill=FOAM + (255,))
    # the whaleboat on the left, riding a crest, with oarsmen and a harpooner standing in the bow
    bx0, bx1, by = 9 * s, 30 * s, 34 * s
    d.polygon([(bx0, by - 2 * s), (bx1, by - 4 * s), (bx1 - 3 * s, by + 1 * s), (bx0 + 3 * s, by + 1.5 * s)],
              fill=BOAT + (255,), outline=INK + (255,))
    for i in range(4):                                            # seated oarsmen with oars
        ox = bx0 + (4 + 4 * i) * s
        oy = by - (2.3 + 0.4 * i) * s
        d.ellipse([ox - 0.9 * s, oy - 3.2 * s, ox + 0.9 * s, oy - 1.4 * s], fill=INK + (255,))
        d.line([(ox, oy - 1.4 * s), (ox, oy)], fill=INK + (255,), width=max(1, int(0.9 * s)))
        d.line([(ox - 2 * s, oy + 3 * s), (ox + 1.5 * s, oy - 1 * s)], fill=INK + (255,), width=max(1, s // 2))
    hx, hy = bx1 - 1.5 * s, by - 4.5 * s                          # the harpooner, arm raised
    d.line([(hx, hy), (hx, hy - 5 * s)], fill=INK + (255,), width=max(1, s))
    d.ellipse([hx - 1 * s, hy - 7 * s, hx + 1 * s, hy - 5 * s], fill=INK + (255,))
    d.line([(hx, hy - 4.5 * s), (hx + 6 * s, hy - 7 * s)], fill=INK + (255,), width=max(1, int(0.6 * s)))
    d.line([(hx + 6 * s, hy - 7 * s), (hx0 + 1 * s, hy0 + 3 * s)], fill=INK + (160,), width=max(1, s // 3))
    # faint ink hatching in the sky, as in an engraving
    for i in range(10):
        yy = y0 + (2 + 1.6 * i) * s
        d.line([(x0 + 2 * s, yy), (x1 - 2 * s - (i % 3) * 3 * s, yy)], fill=INK + (36,), width=max(1, s // 4))
    return im


def paint(tex, ctx):
    k = ctx['k']
    W = ctx['w'] * k
    card = C.upsample(ctx['donor'], (W, W))
    rgba = np.concatenate([card, C.upsample_alpha(ctx['donor'], (W, W))[..., None]], -1)
    # the humpback: the blue-dominated texels inside the picture area
    x0, y0, x1, y1 = [v * k for v in PIC]
    yy, xx = np.mgrid[0:W, 0:W]
    inside = (xx >= 6 * k) & (xx < 59 * k) & (yy >= 12 * k) & (yy < 52 * k)
    parch = (card[..., 0] > card[..., 2] + 0.12) & (C.luminance(card) > 0.55)
    animal = inside & ~parch                                     # anything in the picture not parchment-coloured
    clean = inside & parch
    animal = (C.gblur(animal.astype(float), 1.0 * k) > 0.15) & inside
    clean = clean & ~animal
    base = parchment(rgba, animal, clean, k)
    layer = np.asarray(draw_scene(W, k).filter(ImageFilter.GaussianBlur(0.35 * k)), np.float64) / 255.0
    a = layer[..., 3:4]
    rgb = base * (1 - a) + layer[..., :3] * a
    return np.clip(rgb, 0, 1)        # RGB: the donor's alpha (the scroll's cut-out) is kept


if __name__ == '__main__':
    print('\n'.join(C.run_scene(CFG, paint)))
