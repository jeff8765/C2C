"""Rebuild the h4 contact sheets from pictures already rendered in out/ (no painting, so it is quick).

    python _h4_sheets.py            -> out/h4_sheet.png, out/h4_big.png (all 37 icons) and out/h4_splash_N.png (all wonders)

Same layouts as sheet.py. Scene order and the wonder list are read from icons_h4.py's source (frame 'gold' = World Wonder),
so nothing heavy is imported.
"""
import io, math, os, re
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
src = io.open(os.path.join(HERE, 'icons_h4.py'), encoding='utf-8').read()
ids = re.findall(r'^def (hz_\w+)\(\):', src, re.M)


def _is_ww(i):
    m = re.search(r"^def %s\(\):.*?^    return fin\(cv, ([^\n]*)\)" % i, src, re.S | re.M)
    return bool(m) and m.group(1).startswith("'gold'")


ww = [i for i in ids if _is_ww(i)]

# ---- icon sheets
cols, cw, ch = 10, 150, 150
rows = math.ceil(len(ids) / cols)
sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (40, 40, 44))
d = ImageDraw.Draw(sh)
for i, k in enumerate(ids):
    im = Image.open(os.path.join(OUT, 'png', k + '.png')).convert('RGB')
    x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
    sh.paste(im.resize((128, 128), Image.NEAREST), (x, y))
    d.text((x, y + 130), k[:24], fill=(220, 220, 220))
sh.save(os.path.join(OUT, 'h4_sheet.png'))
bc = 6
rows = math.ceil(len(ids) / bc)
sb = Image.new('RGB', (bc * 200 + 8, rows * 214 + 8), (40, 40, 44))
d = ImageDraw.Draw(sb)
for i, k in enumerate(ids):
    im = Image.open(os.path.join(OUT, 'big', k + '.png')).convert('RGB')
    x, y = 8 + (i % bc) * 200, 8 + (i // bc) * 214
    sb.paste(im, (x, y))
    d.text((x, y + 194), k[:30], fill=(220, 220, 220))
sb.save(os.path.join(OUT, 'h4_big.png'))
print('icons', len(ids))

# ---- splash sheets (6 per sheet)
have = [k for k in ww if os.path.exists(os.path.join(OUT, 'splash', k + '.png'))]
per = 6
for si in range(0, len(have), per):
    chunk = have[si:si + per]
    s = Image.new('RGB', (2 * 488 + 8, 3 * 340 + 8), (40, 40, 44))
    d = ImageDraw.Draw(s)
    for i, k in enumerate(chunk):
        im = Image.open(os.path.join(OUT, 'splash', k + '.png')).convert('RGB').resize((480, 320), Image.LANCZOS)
        x, y = 8 + (i % 2) * 488, 8 + (i // 2) * 340
        s.paste(im, (x, y))
        d.text((x, y + 322), k[:60], fill=(220, 220, 220))
    p = os.path.join(OUT, 'h4_splash_%d.png' % (si // per + 1))
    s.save(p)
    print(p)
print('wonders', len(ww), 'with splash', len(have), 'missing', [k for k in ww if k not in have])
