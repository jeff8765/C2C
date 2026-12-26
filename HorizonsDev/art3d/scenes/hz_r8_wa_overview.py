# -*- coding: utf-8 -*-
"""Round 8 batch WA: one overview picture of all re-skins - per animal the side view of donor and re-skin (from its
sheet_<key>.png), per "Tales of" card the donor card and ours at 4 x.

    python scenes/hz_r8_wa_overview.py      -> out/hz_r8_wa_overview.png
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

ANIMALS = ['puma', 'leopard', 'coyote', 'wild_yak', 'irish_elk', 'woolly_rhinoceros', 'diprotodon', 'elephant_seal',
           'sperm_whale', 'common_octopus', 'andean_condor', 'green_anaconda', 'resplendent_quetzal', 'dodo',
           'white_stork', 'pangolin']
CARDS = [('talesof_sperm_whale', 'ART_DEF_UNIT_TALESOF_HUMPBACK_WHALE', 'talesof_humpback.dds'),
         ('talesof_common_octopus', 'ART_DEF_UNIT_TALESOF_KRAKEN', 'talesof_giantsquid.dds')]


def card_img(path):
    hd, lv, _ = C.dds_levels(path)
    a = lv[0].astype(float)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    chk = np.where((((yy // 4) + (xx // 4)) % 2)[..., None] == 0, 200, 150)
    rgb = a[..., :3] * (a[..., 3:4] / 255) + chk * (1 - a[..., 3:4] / 255)
    return Image.fromarray(rgb.astype(np.uint8)).resize((220, 220), Image.NEAREST)


if __name__ == '__main__':
    cells = []
    for k in ANIMALS:
        sh = Image.open(os.path.join(C.OUT, 'hz_r8_wa_' + k, 'sheet_%s.png' % k))
        cells.append((k, sh.crop((0, 34, 618, 258))))
    for k, art, tex in CARDS:
        im = Image.new('RGB', (618, 224), (30, 32, 36))
        im.paste(card_img(os.path.join(C.DONORS, art, tex)), (6, 2))
        im.paste(card_img(os.path.join(C.OUT, 'hz_r8_wa_' + k, 'hz_%s.dds' % k)), (312, 2))
        cells.append((k, im))
    cols = 2
    rows = (len(cells) + cols - 1) // cols
    W, H = 618, 224 + 18
    sheet = Image.new('RGB', (cols * W + 10, rows * H + 30), (22, 24, 28))
    d = ImageDraw.Draw(sheet)
    d.text((6, 8), 'Round 8 batch WA re-skins: per cell the DONOR (left) and the RE-SKIN (right); animals from the east at '
                   'their art define scale, cards at 4 x', fill=(235, 235, 235))
    for i, (k, im) in enumerate(cells):
        x, y = (i % cols) * W + 5, (i // cols) * H + 28
        d.text((x + 4, y), 'hz_' + k, fill=(230, 220, 160))
        sheet.paste(im, (x, y + 14))
    out = os.path.join(C.OUT, 'hz_r8_wa_overview.png')
    sheet.save(out)
    print(out)
