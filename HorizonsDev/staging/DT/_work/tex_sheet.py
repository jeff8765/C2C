# Contact sheet of candidate terrain detail textures (extracted with tools/fpk_extract.py into _work/tex).
import os, glob
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, "tex")
names = sorted(glob.glob(os.path.join(src, "*land__*.dds")))
S = 160
sheet = Image.new("RGB", (S * 6, (S + 14) * ((len(names) + 5) // 6)), "white")
d = ImageDraw.Draw(sheet)
for i, p in enumerate(names):
    try:
        im = Image.open(p).convert("RGB").resize((S, S))
    except Exception as e:
        print(p, e); continue
    x, y = (i % 6) * S, (i // 6) * (S + 14)
    sheet.paste(im, (x, y + 14))
    d.text((x + 2, y), os.path.basename(p).split("land__")[1][:-4], fill="black")
sheet.save(os.path.join(HERE, "tex_sheet.png"))
print(len(names))
