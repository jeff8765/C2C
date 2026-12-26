# -*- coding: utf-8 -*-
"""BR stage 1, read-only: empty cells of the LIVE font textures, per symbol row (row 0 = y0).
A cell is empty when its alpha maximum is <= 24 (same test as tools/core_units.font_empty_cells).
Also reports cells that hold the plain white placeholder square (alpha high, all pixels near-white, low variance)."""
import os
from PIL import Image

FONTS = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/Assets/res/Fonts"
SPEC = {"GameFont.tga": dict(pitch=21, cell=20, y0=72), "GameFont_75.tga": dict(pitch=17, cell=16, y0=56)}
COLS = 25

res = {}
for fn, sp in SPEC.items():
    im = Image.open(os.path.join(FONTS, fn)).convert('RGBA')
    W, H = im.size
    rows = (H - sp['y0']) // sp['pitch']
    a = im.getchannel('A')
    empty = set()
    white = set()
    for r in range(rows):
        for c in range(COLS):
            x0 = c * sp['pitch']
            y0 = sp['y0'] + r * sp['pitch']
            box = (x0, y0, x0 + sp['cell'], y0 + sp['cell'])
            if box[3] > H:
                continue
            if a.crop(box).getextrema()[1] <= 24:
                empty.add((r, c))
            else:
                rgb = im.crop(box).convert('RGB')
                ex = rgb.getextrema()
                if all(lo >= 230 for lo, hi in ex):
                    white.add((r, c))
    res[fn] = (rows, empty, white, im.size)

(rA, eA, wA, sA), (rB, eB, wB, sB) = res["GameFont.tga"], res["GameFont_75.tga"]
print('sizes', sA, sB, 'symbol rows', rA, rB)
both = sorted(eA & eB)
bothw = sorted(wA & wB)
print('empty in both:', len(both))
for r in range(max(rA, rB)):
    e = [c for (rr, c) in both if rr == r]
    w = [c for (rr, c) in bothw if rr == r]
    if e or w:
        print('row %2d  empty %2d %s  | white %2d %s' % (r, len(e), e, len(w), w))
bonus_empty = [(r - 17) * 25 + c for (r, c) in both if r >= 17]
print('bonus indices empty in both:', bonus_empty)
