# Contact sheet of a picture run:  python sheet.py <run> [cols] [cell width]  -> bench\out\<run>\shots\_sheet.png
import os, sys
from PIL import Image, ImageDraw
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
run = sys.argv[1]
cols = int(sys.argv[2]) if len(sys.argv) > 2 else 3
w = int(sys.argv[3]) if len(sys.argv) > 3 else 640
d = os.path.join(HZ, 'bench', 'out', run, 'shots')
files = sorted([f for f in os.listdir(d) if f.endswith('.png') and not f.startswith('_')], key=lambda f: os.path.getmtime(os.path.join(d, f)))
ims = [Image.open(os.path.join(d, f)).convert('RGB') for f in files]
h = int(w * ims[0].size[1] / ims[0].size[0])
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (cols * w, rows * (h + 16)), (20, 20, 20))
dr = ImageDraw.Draw(sheet)
for k, (f, im) in enumerate(zip(files, ims)):
    x, y = (k % cols) * w, (k // cols) * (h + 16)
    sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y + 16))
    dr.text((x + 4, y + 2), f, fill=(255, 255, 120))
out = os.path.join(d, '_sheet.png')
sheet.save(out)
print(out, sheet.size, len(files), 'pictures:', ' '.join(files))
