# Round 8 bench owner: contact sheets of a picture run's frames.
#   python sheets.py <shots folder> <out folder> <prefix> [--cols 4] [--per 16] [--only _a]
# Every frame scaled to 480 px wide, its file name under it; sheets <prefix>_01.png ... in <out folder>.
import os, sys
from PIL import Image, ImageDraw


def main():
    src, dst, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
    cols = int(sys.argv[sys.argv.index('--cols') + 1]) if '--cols' in sys.argv else 4
    per = int(sys.argv[sys.argv.index('--per') + 1]) if '--per' in sys.argv else 16
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else ''
    os.makedirs(dst, exist_ok=True)
    files = sorted(f for f in os.listdir(src) if f.lower().endswith('.png') and not f.startswith('_') and only in f)
    w, h, lab = 480, 270, 18
    for s in range(0, len(files), per):
        chunk = files[s:s + per]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * w, rows * (h + lab)), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for i, f in enumerate(chunk):
            im = Image.open(os.path.join(src, f)).convert('RGB')
            im.thumbnail((w, h))
            x, y = (i % cols) * w, (i // cols) * (h + lab)
            sheet.paste(im, (x, y))
            d.text((x + 4, y + h + 2), f[:-4], fill=(230, 230, 230))
        out = os.path.join(dst, '%s_%02d.png' % (prefix, s // per + 1))
        sheet.save(out)
        print(out, len(chunk))


if __name__ == '__main__':
    main()
