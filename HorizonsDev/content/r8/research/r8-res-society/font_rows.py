"""Crop symbol rows 10-14 of GameFont.tga (read-only) to look at the property / invisible glyph cells.
Row r starts at character 8475 + 25*r (row 12 = 8775 = property base, row 11 col 2 = invisible base 8752)."""
from PIL import Image
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
im = Image.open(MOD + "/Assets/res/Fonts/GameFont.tga").convert("RGBA")
print(im.size)
y0 = 72 + 10 * 21
crop = im.crop((0, y0, 528, y0 + 5 * 21))
bg = Image.new("RGBA", crop.size, (40, 40, 40, 255))
bg.alpha_composite(crop)
bg = bg.resize((crop.size[0] * 3, crop.size[1] * 3), Image.NEAREST)
out = __file__.replace("font_rows.py", "font_rows_10_14.png")
bg.convert("RGB").save(out)
# emptiness per cell (alpha>0 count, ignoring 1px separators)
for r in range(10, 15):
    row = []
    for c in range(25):
        x = c * 21 + 1
        y = 72 + r * 21 + 1
        cell = im.crop((x, y, x + 19, y + 19))
        n = sum(1 for p in cell.getdata() if p[3] > 0 and not (p[0] > 200 and p[2] > 200 and p[1] < 50))
        row.append(n)
    print(r, row)
