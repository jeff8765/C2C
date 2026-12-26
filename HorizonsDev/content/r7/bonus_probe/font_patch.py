# -*- coding: utf-8 -*-
"""Round 7: put new resource glyphs into COPIES of the game's font textures (never into Assets - installing the two
files is the coordinator's step, with a backup of the originals).

    python font_patch.py <out dir> <index>=<glyph20.png>[,<glyph16.png>] [<index>=...] ...
    python font_patch.py --selftest

  <index>      FontButtonIndex of the new glyph: 233 .. 249 are the empty cells of the last bonus row of both
               textures (font_cells.py lists them); a used cell is refused unless --overwrite is given.
  <glyph20>    20 x 20 RGBA picture for GameFont.tga; <glyph16> 16 x 16 for GameFont_75.tga (if left out, the 20 px
               picture is reduced with LANCZOS).  Transparent background; keep the glyph inside the cell.

Writes <out dir>\\GameFont.tga and <out dir>\\GameFont_75.tga:
  * same header as the original (type 10 RLE, 32 bit, origin bottom-left, 8 alpha bits),
  * image stream written by PIL - for the unchanged picture PIL's stream is byte-identical to the original's
    (checked by --selftest), so only the rows that hold new glyphs differ,
  * the original TGA 2.0 extension area (495 bytes, written by paint.net) and footer are re-attached.
Every pixel outside the patched cells is verified to be unchanged after re-reading the written file.

Grid facts (ENGINE_FACTS_R7_BONUS.md section 3): 25 cells per symbol row; GameFont.tga: cell 20 px, pitch 21,
first symbol row at y = 72; GameFont_75.tga: cell 16, pitch 17, first symbol row at y = 56; bonus glyph i is in
symbol row 17 + i // 25, column i % 25; the game shows it as character 8900 + i.
"""
import io
import os
import struct
import sys

from PIL import Image

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
SRC = os.path.join(MOD, "Assets", "res", "Fonts")
SPEC = {"GameFont.tga": dict(pitch=21, cell=20, y0=72), "GameFont_75.tga": dict(pitch=17, cell=16, y0=56)}
BONUS_ROW0 = 17
COLS = 25


def cell_box(spec, idx):
    row = BONUS_ROW0 + idx // COLS
    col = idx % COLS
    x0 = col * spec["pitch"]
    y0 = spec["y0"] + row * spec["pitch"]
    return x0, y0, x0 + spec["cell"], y0 + spec["cell"]


def split_original(data):
    """-> (header 18 bytes, stream, trailer = extension area + footer or just footer or b'')"""
    if data[-18:-1] == b"TRUEVISION-XFILE.":
        ext = struct.unpack("<I", data[-26:-22])[0]
        if ext:
            return data[:18], data[18:ext], data[ext:]
        return data[:18], data[18:-26], data[-26:]
    return data[:18], data[18:], b""


def encode(im):
    """PIL RLE TGA of im -> (header, stream)"""
    buf = io.BytesIO()
    im.save(buf, format="TGA", rle=True)
    d = buf.getvalue()
    h, s, t = split_original(d)
    return h, s


def patch(fn, glyphs, overwrite=False):
    """glyphs: {index: PIL RGBA image of the cell size}. Returns bytes of the new file."""
    spec = SPEC[fn]
    path = os.path.join(SRC, fn)
    orig = open(path, "rb").read()
    head, stream, trailer = split_original(orig)
    im = Image.open(path)
    im.load()
    assert im.mode == "RGBA", im.mode
    h0, s0 = encode(im)
    assert h0 == head and s0 == stream, "PIL does not reproduce the original stream of %s - do not use this tool" % fn
    W, H = im.size
    rows_total = (H - spec["y0"]) // spec["pitch"]
    max_idx = (rows_total - BONUS_ROW0) * COLS - 1
    new = im.copy()
    px = im.load()
    for idx, g in sorted(glyphs.items()):
        if idx < 0 or idx > max_idx:
            raise SystemExit("%s: index %d is outside the bonus cells 0..%d" % (fn, idx, max_idx))
        x0, y0, x1, y1 = cell_box(spec, idx)
        used = sum(1 for y in range(y0, y1) for x in range(x0, x1) if px[x, y][3] > 24)
        if used and not overwrite:
            raise SystemExit("%s: cell %d already holds a glyph (%d opaque pixels); pass --overwrite to replace it" % (fn, idx, used))
        g = g.convert("RGBA")
        if g.size != (spec["cell"], spec["cell"]):
            raise SystemExit("%s: glyph for index %d is %s, needs %dx%d" % (fn, idx, g.size, spec["cell"], spec["cell"]))
        new.paste(g, (x0, y0))          # paste replaces the cell, alpha included
    h1, s1 = encode(new)
    assert h1 == head
    if trailer and len(trailer) > 26:
        # extension area + footer: the footer's extension offset must point at the new position
        ext_area = trailer[:-26]
        footer = struct.pack("<II", 18 + len(s1), 0) + trailer[-18:]
        out = head + s1 + ext_area + footer
    else:
        out = head + s1 + trailer
    # verify
    back = Image.open(io.BytesIO(out))
    back.load()
    assert back.size == im.size and back.mode == "RGBA"
    bp = back.load()
    cells = [cell_box(spec, i) for i in glyphs]
    diff_outside = 0
    for y in range(H):
        for x in range(W):
            if bp[x, y] != px[x, y]:
                if not any(x0 <= x < x1 and y0 <= y < y1 for (x0, y0, x1, y1) in cells):
                    diff_outside += 1
    assert diff_outside == 0, "%d pixels changed outside the patched cells" % diff_outside
    return out


def selftest():
    import tempfile
    for fn, spec in SPEC.items():
        c = spec["cell"]
        g = Image.new("RGBA", (c, c), (0, 0, 0, 0))
        for i in range(3, c - 3):
            for j in range(3, c - 3):
                g.putpixel((i, j), (200, 40, 40, 255))
        out = patch(fn, {233: g, 249: g})
        orig = open(os.path.join(SRC, fn), "rb").read()
        print("%s: original %d bytes, patched %d bytes, header same %s, trailer bytes kept %s" % (
            fn, len(orig), len(out), out[:18] == orig[:18], out[-18:] == orig[-18:]))
        try:
            patch(fn, {0: g})
            print("   ERROR: used cell accepted")
        except SystemExit as e:
            print("   used cell refused:", str(e)[:70])
    print("selftest ok (nothing written)")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--selftest" in sys.argv:
        selftest()
        return
    out = args[0]
    os.makedirs(out, exist_ok=True)
    g20, g16 = {}, {}
    for a in args[1:]:
        idx, files = a.split("=", 1)
        parts = files.split(",")
        im20 = Image.open(parts[0]).convert("RGBA")
        g20[int(idx)] = im20
        g16[int(idx)] = Image.open(parts[1]).convert("RGBA") if len(parts) > 1 else im20.resize((16, 16), Image.LANCZOS)
    for fn, gl in (("GameFont.tga", g20), ("GameFont_75.tga", g16)):
        data = patch(fn, gl, overwrite="--overwrite" in sys.argv)
        with open(os.path.join(out, fn), "wb") as f:
            f.write(data)
        print("wrote", os.path.join(out, fn), len(data), "bytes;", len(gl), "glyphs:", sorted(gl))


if __name__ == "__main__":
    main()
