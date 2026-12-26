# -*- coding: utf-8 -*-
"""Round 7 engine research: the bonus glyph cells of GameFont.tga / GameFont_75.tga.

Facts used (see ENGINE_FACTS_R7_BONUS.md section 3): symbol rows of 25 cells; GameFont.tga cell pitch 21 px (20 px
glyph + 1 px line), first symbol row at y = 72; GameFont_75.tga pitch 17 (16 + 1), first symbol row at y = 56;
bonus glyph index i sits in symbol row 17 + i // 25, column i % 25 (char code 8900 + i).

    python font_cells.py            report which bonus cells are empty, write font\bonus_cells.png (labelled sheet),
                                    and run a load -> save -> reload round trip of both TGA files into font\roundtrip_*.tga
Read-only for the game (nothing under Assets is written)."""
import os, struct, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets\res\Fonts"
OUT = os.path.join(HERE, "font")
SPEC = {"GameFont.tga": dict(pitch=21, cell=20, y0=72), "GameFont_75.tga": dict(pitch=17, cell=16, y0=56)}
BONUS_ROW0 = 17
COLS = 25


def cell_box(spec, idx):
    row = BONUS_ROW0 + idx // COLS
    col = idx % COLS
    x0 = col * spec["pitch"]
    y0 = spec["y0"] + row * spec["pitch"]
    return x0, y0, x0 + spec["cell"], y0 + spec["cell"]


def header(path):
    d = open(path, "rb").read(18)
    idlen, cmap, itype, cs, cl, cd, xo, yo, w, h, bpp, desc = struct.unpack("<BBBHHBHHHHBB", d)
    return dict(idlen=idlen, cmap=cmap, type=itype, w=w, h=h, bpp=bpp, desc=desc)


def main():
    os.makedirs(OUT, exist_ok=True)
    for fn, spec in SPEC.items():
        p = os.path.join(SRC, fn)
        im = Image.open(p)
        im.load()
        rgba = im.convert("RGBA")
        W, H = rgba.size
        rows_total = (H - spec["y0"]) // spec["pitch"]
        cells = (rows_total - BONUS_ROW0) * COLS
        print("%s: %dx%d, header %s, PIL info %s" % (fn, W, H, header(p), dict((k, v) for k, v in im.info.items() if k != "icc_profile")))
        print("   symbol rows %d (0..%d), bonus rows %d..%d -> bonus cells 0..%d" % (rows_total, rows_total - 1, BONUS_ROW0, rows_total - 1, cells - 1))
        px = rgba.load()
        empty = []
        for i in range(cells):
            x0, y0, x1, y1 = cell_box(spec, i)
            n = 0
            for y in range(y0, y1):
                for x in range(x0, x1):
                    if px[x, y][3] > 24:
                        n += 1
            if n == 0:
                empty.append(i)
        print("   empty bonus cells (no pixel with alpha > 24):", empty)
        # the grid lines around a cell: colours on the line right of / below the first bonus cell
        x0, y0, x1, y1 = cell_box(spec, 0)
        print("   line right of cell 0: %s ... last row %s ; line below: %s" % (px[x1, y0], px[x1, y1 - 1], px[x0, y1]))
        # round trip
        rt = os.path.join(OUT, "roundtrip_" + fn)
        im.save(rt, rle=True)
        im2 = Image.open(rt)
        im2.load()
        same = (im2.mode == im.mode and im2.size == im.size and im2.tobytes() == im.tobytes())
        print("   round trip: wrote %s (%d bytes, original %d), header %s, pixels identical: %s" % (os.path.basename(rt), os.path.getsize(rt), os.path.getsize(p), header(rt), same))
        if fn == "GameFont.tga":
            # labelled sheet of the bonus rows, 3x
            top = spec["y0"] + BONUS_ROW0 * spec["pitch"]
            crop = rgba.crop((0, top, COLS * spec["pitch"], H))
            bg = Image.new("RGBA", crop.size, (60, 60, 60, 255))
            bg.alpha_composite(crop)
            big = bg.resize((crop.size[0] * 3, crop.size[1] * 3), Image.NEAREST).convert("RGB")
            d = ImageDraw.Draw(big)
            for i in range(cells):
                x0, y0, x1, y1 = cell_box(spec, i)
                d.text((x0 * 3 + 2, (y0 - top) * 3 + 1), str(i), fill=(255, 255, 0) if i not in empty else (0, 255, 0))
            big.save(os.path.join(OUT, "bonus_cells.png"))
            print("   wrote font\bonus_cells.png")


if __name__ == "__main__":
    main()
