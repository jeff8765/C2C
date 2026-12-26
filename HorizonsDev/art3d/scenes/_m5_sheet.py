# -*- coding: utf-8 -*-
"""M5's contact sheet: the nine round-6 space landmarks at game zoom (plot about 120 px wide) on their own terrain,
plus their buttons -> art3d/out/sheet_m5.png.   python scenes/_m5_sheet.py [name ...]"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.path.insert(0, ART)
import preview  # noqa: E402

ITEMS = [('great_red_spot', 'jupiter'), ('saturn_hexagon', 'saturn'), ('great_dark_spot', 'neptune'),
         ('shangri_la', 'titan'), ('tiger_stripes', 'enceladus'), ('wunda', 'umbriel'),
         ('triton_geysers', 'triton'), ('halley', 'outer_solar_system'), ('arrokoth', 'kuiper_belt_object')]


def game_zoom(nif, terrain, ss=2, W=640, H=420):
    m = preview.Model(nif)
    dist = 1700.0
    for _ in range(3):
        cam = preview.oblique(target=(0, 0, 0), dist=dist, pitch=50, W=W * ss, H=H * ss, fov=40)
        probe = cam.project(np.array([[-preview.PLOT / 2, 0, 0], [preview.PLOT / 2, 0, 0]]))
        width = abs(probe[0][1] - probe[0][0]) / ss
        dist *= width / 120.0
    img = preview.render([m], cam, terrain)
    im = Image.fromarray(np.clip(np.round(img * 255), 0, 255).astype(np.uint8), 'RGB').resize((W, H), Image.LANCZOS)
    cx, cy = W // 2, H // 2
    return im.crop((cx - 130, cy - 150, cx + 130, cy + 80))       # the plot and a ring of neighbours


def main(names=None):
    items = [it for it in ITEMS if not names or it[0] in names]
    tiles = []
    for name, terr in items:
        nm = 'hz_nw_' + name
        d = os.path.join(ART, 'out', nm)
        t = game_zoom(os.path.join(d, nm + '.nif'), terr)
        b = Image.open(os.path.join(d, nm + '_button.png')).convert('RGB')
        tiles.append((name, terr, t, b))
        print('rendered', name)
    cols = 3
    tw, th = 260 + 74, 230
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (tw + 8) + 8, rows * (th + 30) + 8), (30, 32, 36))
    dr = ImageDraw.Draw(sheet)
    for i, (name, terr, t, b) in enumerate(tiles):
        x = 8 + (i % cols) * (tw + 8)
        y = 8 + (i // cols) * (th + 30)
        sheet.paste(t, (x, y + 22))
        sheet.paste(b, (x + 266, y + 22))
        sheet.paste(b.resize((32, 32), Image.LANCZOS), (x + 266, y + 92))
        dr.text((x, y + 4), '%s  (%s)' % (name, terr), fill=(230, 230, 230))
    out = os.path.join(ART, 'out', 'sheet_m5.png' if not names else 'sheet_m5_part.png')
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    main(sys.argv[1:] or None)
