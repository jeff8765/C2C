# -*- coding: utf-8 -*-
"""Contact sheet of modeller M1's ten landmarks at game zoom (plot about 120 px wide), each on its first terrain,
plus a 2x enlargement row, written to out/sheet_m1.png.

    python scenes\_m1_sheet.py [name ...]        (default: all ten)
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import _m1_common as cm  # noqa: E402

ALL = [('grand_canyon', 'rocky'), ('monument_valley', 'desert'), ('bear_lodge', 'plains'), ('cappadocia', 'rocky'),
       ('tsingy', 'scrub'), ('zhangjiajie', 'lush'), ('zhangye_danxia', 'badland'), ('bungle_bungle', 'scrub'),
       ('chocolate_hills', 'grassland'), ('richat', 'desert')]


def main(names):
    items = [(n, t) for n, t in ALL if not names or n in names]
    tiles = []
    for n, t in items:
        nif = os.path.join(cm.OUT, 'hz_nw_' + n, 'hz_nw_' + n + '.nif')
        tiles.append((n, t, cm.game_tile(nif, t, w=200, h=170)))
        print('rendered', n)
    cols = 5
    tw, th = 200, 170
    pad, lab = 6, 16
    rows = (len(tiles) + cols - 1) // cols
    W = pad + cols * (tw + pad)
    H = pad + rows * (lab + th + pad) + pad + rows * (lab + 2 * th // 2 + pad)
    sheet = Image.new('RGB', (W, pad + rows * (lab + th + pad)), (30, 32, 36))
    dr = ImageDraw.Draw(sheet)
    for i, (n, t, im) in enumerate(tiles):
        x = pad + (i % cols) * (tw + pad)
        y = pad + (i // cols) * (lab + th + pad)
        dr.text((x, y), '%s (%s)' % (n, t), fill=(225, 225, 225))
        sheet.paste(im, (x, y + lab))
    out = os.path.join(cm.OUT, 'sheet_m1.png')
    sheet.save(out)
    big = sheet.resize((sheet.width * 2, sheet.height * 2), Image.LANCZOS)
    big.save(os.path.join(cm.OUT, 'sheet_m1_x2.png'))
    print(out)


if __name__ == '__main__':
    main(sys.argv[1:])
