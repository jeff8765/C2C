"""Compose the close-up and the drop-6 tile of several review sheets into one picture (economical review).
python montage.py out.png name1 name2 ...   (names = folders under art3d/out/r10)"""
import os, sys
from PIL import Image
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'art3d', 'out', 'r10'))
# review.png tiles: 8 px margin, each tile = 16 px label + image, tiles stacked with 24 px gaps (G._sheet)
tiles = []
for n in sys.argv[2:]:
    im = Image.open(os.path.join(R, n, 'review.png'))
    W = im.width
    # tile heights: close 380, game 368, oblique 380, rough 380, rough 380 (in the sheet's own order)
    hs = [380, 368, 380, 380, 380]
    ys, y = [], 8
    for h in hs:
        ys.append(y + 16)
        y += h + 24
    close = im.crop((8, ys[0] + 60, 8 + 520, ys[0] + 320))
    rough = im.crop((8, ys[4] + 60, 8 + 520, ys[4] + 320))
    tiles.append((close, rough))
out = Image.new('RGB', (1040, 260 * len(tiles)), (30, 30, 30))
for k, (a, b) in enumerate(tiles):
    out.paste(a, (0, 260 * k))
    out.paste(b, (520, 260 * k))
out.save(sys.argv[1])
print(sys.argv[1])
