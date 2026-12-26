# imgdiff.py <shots dir> <a> <b> [x0 y0 x1 y1]: mean absolute difference (0-255) of two pictures, whole frame and in a box.
# (r10-bench, 2026-11-16; judges P2 frames and P8 offsets)
import sys, os
from PIL import Image, ImageChops, ImageStat
d = sys.argv[1]
a = Image.open(os.path.join(d, sys.argv[2] + '.png')).convert('L')
b = Image.open(os.path.join(d, sys.argv[3] + '.png')).convert('L')
diff = ImageChops.difference(a, b)
print('%s vs %s: whole %.2f' % (sys.argv[2], sys.argv[3], ImageStat.Stat(diff).mean[0]), end='')
if len(sys.argv) > 7:
    box = tuple(int(v) for v in sys.argv[4:8])
    print(', box %s %.2f' % (box, ImageStat.Stat(diff.crop(box)).mean[0]), end='')
print()
