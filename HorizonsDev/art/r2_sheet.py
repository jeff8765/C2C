# -*- coding: utf-8 -*-
"""Contact sheet of rendered round-2 pictures, for reviewing with the Read tool.

    python r2_sheet.py <mode> <ids file or comma list> <out.png>

    mode = icon | splash | event | portrait | flag      (pictures are read from prod/<mode>/<id>.png)

Icons are shown at 3x (and once at true size underneath), flags at 2x on a mid-grey ground with the emblem as it will
look tinted, splashes at half size, event pictures and portraits at full size.  Missing pictures are listed.
"""
import os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, 'prod')


def main():
    mode, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
    if os.path.exists(src):
        ids = [l.strip() for l in open(src) if l.strip()]
    else:
        ids = [s.strip() for s in src.split(',') if s.strip()]
    have = [k for k in ids if os.path.exists(os.path.join(PROD, mode, k + '.png'))]
    miss = [k for k in ids if k not in have]
    cell = {'icon': (200, 280, 5), 'splash': (368, 262, 3), 'event': (264, 280, 4), 'portrait': (360, 476, 3), 'flag': (264, 284, 4)}[mode]
    cw, ch, cols = cell
    rows = max(1, (len(have) + cols - 1) // cols)
    sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (44, 44, 48))
    d = ImageDraw.Draw(sh)
    for i, k in enumerate(have):
        im = Image.open(os.path.join(PROD, mode, k + '.png')).convert('RGB')
        x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
        if mode == 'icon':
            sh.paste(im.resize((192, 192), Image.NEAREST), (x, y))
            sh.paste(im, (x, y + 196))
            sh.paste(im.resize((32, 32), Image.LANCZOS), (x + 72, y + 196))
            d.text((x, y + 264), k[:30], fill=(215, 215, 215))
        elif mode == 'splash':
            sh.paste(im.resize((360, 240), Image.LANCZOS), (x, y))
            d.text((x, y + 244), k[:52], fill=(215, 215, 215))
        elif mode == 'flag':
            # the game tints the white emblem: show it on a coloured field
            g = im.convert('L').resize((256, 256), Image.LANCZOS)
            field = Image.new('RGB', (256, 256), (150, 40, 40))
            field.paste(Image.new('RGB', (256, 256), (240, 220, 150)), (0, 0), g)
            sh.paste(field, (x, y))
            d.text((x, y + 260), k[:36], fill=(215, 215, 215))
        else:
            sh.paste(im, (x, y))
            d.text((x, y + im.size[1] + 4), k[:44], fill=(215, 215, 215))
    sh.save(out)
    print('%s: %d pictures on %s%s' % (mode, len(have), out, ('; MISSING: ' + ', '.join(miss)) if miss else ''))


if __name__ == '__main__':
    main()
