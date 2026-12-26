# crop2.py <shots dir> <out png> <x0> <y0> <x1> <y1> <name1> <name2> ...: crops the same box from several pictures and
# puts them side by side (for judging P2 animation frames / P6 era swaps by eye).  (r10-bench, 2026-11-16)
import sys, os
from PIL import Image
d, out = sys.argv[1], sys.argv[2]
box = tuple(int(v) for v in sys.argv[3:7])
names = sys.argv[7:]
ims = [Image.open(os.path.join(d, n + '.png')).convert('RGB').crop(box) for n in names]
w, h = ims[0].size
sheet = Image.new('RGB', (w * len(ims) + 8 * (len(ims) - 1), h), (255, 255, 255))
for i, im in enumerate(ims):
    sheet.paste(im, (i * (w + 8), 0))
sheet.save(out)
print('%s: %d crops of %dx%d' % (out, len(ims), w, h))
