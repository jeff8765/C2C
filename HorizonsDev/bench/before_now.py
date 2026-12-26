"""before_now - the same pictures of two bench runs side by side, for the user.

    python before_now.py RUN_BEFORE RUN_NOW OUT.jpg name=caption [name=caption ...]        name = file in out/RUN/shots, without .png"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
if len(sys.argv) < 5:
    sys.exit(__doc__)
before, now, out = sys.argv[1:4]
font = ImageFont.truetype(r'C:\Windows\Fonts\segoeui.ttf', 22)
W, H, CAP, GAP = 960, 600, 40, 8
rows = [a.split('=', 1) for a in sys.argv[4:]]
im = Image.new('RGB', (2 * W + 3 * GAP, GAP + len(rows) * (H + CAP + GAP)), (26, 27, 31))
d = ImageDraw.Draw(im)
for i, (name, cap) in enumerate(rows):
    for j, (run, word) in enumerate(((before, 'before'), (now, 'now'))):
        p = Image.open(os.path.join(B, run, 'shots', name + '.png')).convert('RGB')
        s = max(W / p.width, H / p.height)
        p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
        x, y = (p.width - W) // 2, (p.height - H) // 2
        p = p.crop((x, y, x + W, y + H))
        X, Y = GAP + j * (W + GAP), GAP + i * (H + CAP + GAP)
        im.paste(p, (X, Y))
        d.text((X + 6, Y + H + 4), '%s: %s' % (cap, word), font=font, fill=(235, 235, 235))
im.save(out, quality=92)
print(out, im.size)
