# -*- coding: utf-8 -*-
"""Check the colour of the reserved (white) religion / corporation cells and their separator pixels."""
import os
from collections import Counter
from PIL import Image

SRC = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets\res\Fonts"
SPEC = {"GameFont.tga": dict(pitch=21, cell=20, y0=72), "GameFont_75.tga": dict(pitch=17, cell=16, y0=56)}

for fn, spec in SPEC.items():
    im = Image.open(os.path.join(SRC, fn)).convert("RGBA")
    px = im.load()
    for ch in (8606, 8608, 8649, 8694, 8696, 8749, 8750, 8780):
        r, c = divmod(ch - 8475, 25)
        x0 = c * spec["pitch"]; y0 = spec["y0"] + r * spec["pitch"]
        cnt = Counter(px[x, y] for y in range(y0, y0 + spec["cell"]) for x in range(x0, x0 + spec["cell"]))
        right = Counter(px[x0 + spec["cell"], y] for y in range(y0, y0 + spec["pitch"]))
        below = Counter(px[x, y0 + spec["cell"]] for x in range(x0, x0 + spec["pitch"]))
        print(fn, ch, "cell", cnt.most_common(3), "| right line", right.most_common(3), "| line below", below.most_common(3))
    # compare with backup
    bak = os.path.join(SRC, fn + ".pre-horizons.bak")
    if os.path.exists(bak):
        b = Image.open(bak).convert("RGBA")
        print(fn, "size equal to pre-horizons backup:", b.size == im.size)
