# -*- coding: utf-8 -*-
"""Round 8 research: occupancy of the religion / corporation glyph cells (symbol rows 3-10) in both game fonts.

char = 8475 + 25 * row + col (row 3 col 0 = 8550 = religion TGA 0; row 7 col 0 = 8650 = corporation TGA 0).
Religion TGA t -> chars 8550+2t (normal), 8551+2t (holy city). Corporation TGA t -> 8650+2t, 8651+2t (HQ).
Read-only for the game; writes sheets next to this script."""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets\res\Fonts"
SPEC = {"GameFont.tga": dict(pitch=21, cell=20, y0=72), "GameFont_75.tga": dict(pitch=17, cell=16, y0=56)}
COLS = 25


def box(spec, row, col):
    x0 = col * spec["pitch"]
    y0 = spec["y0"] + row * spec["pitch"]
    return x0, y0, x0 + spec["cell"], y0 + spec["cell"]


def count(px, b):
    n = 0
    for y in range(b[1], b[3]):
        for x in range(b[0], b[2]):
            if px[x, y][3] > 24:
                n += 1
    return n


def main():
    for fn, spec in SPEC.items():
        im = Image.open(os.path.join(SRC, fn)).convert("RGBA")
        px = im.load()
        W, H = im.size
        rows_total = (H - spec["y0"]) // spec["pitch"]
        print("%s %dx%d symbol rows %d" % (fn, W, H, rows_total))
        for row in range(0, 17):
            occ = []
            for col in range(COLS):
                occ.append(count(px, box(spec, row, col)))
            print("  row %2d char %d: %s" % (row, 8475 + 25 * row, " ".join("%3d" % o for o in occ)))
        # religion / corp tables
        for kind, base in (("religion", 8550), ("corporation", 8650)):
            free = []
            used = []
            for t in range(50):
                c1 = base + 2 * t
                cells = []
                for c in (c1, c1 + 1):
                    r, col = divmod(c - 8475, 25)
                    cells.append(count(px, box(spec, r, col)))
                (used if (cells[0] or cells[1]) else free).append((t, cells))
            print("  %s TGA slots with a picture: %s" % (kind, [u[0] for u in used]))
            print("  %s TGA slots empty (both cells): %s" % (kind, [f[0] for f in free]))
            half = [u for u in used if not (u[1][0] and u[1][1])]
            if half:
                print("  %s half-filled slots: %s" % (kind, half))
        # sheet rows 0..16 magnified
        sc = 3 if fn == "GameFont.tga" else 4
        top = spec["y0"]
        crop = im.crop((0, top, COLS * spec["pitch"], top + 17 * spec["pitch"]))
        bg = Image.new("RGBA", crop.size, (60, 60, 60, 255))
        bg.alpha_composite(crop)
        big = bg.resize((crop.size[0] * sc, crop.size[1] * sc), Image.NEAREST).convert("RGB")
        d = ImageDraw.Draw(big)
        for row in range(17):
            for col in range(COLS):
                x0, y0, _, _ = box(spec, row, col)
                d.text((x0 * sc + 1, (y0 - top) * sc), str(8475 + 25 * row + col - 8000), fill=(255, 255, 0))
        out = os.path.join(HERE, "rows0_16_" + fn.replace(".tga", ".png"))
        big.save(out)
        print("  wrote", out)
        # top part of texture above y0 (regular font) size
        print("  y0 area height", top)


main()
