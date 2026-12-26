import os, sys, json
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
PROD = sys.argv[1]
ids = json.load(open(os.path.join(HERE, 'images.json')))
site = os.path.join(HERE, 'site')
for d in ('img', 'img/s', 'img/e'):
    os.makedirs(os.path.join(site, d), exist_ok=True)
cols = 16; n = len(ids['icons']); rows = (n + cols - 1) // cols
sheet = Image.new('RGBA', (cols * 64, rows * 64), (0, 0, 0, 0))
for i, a in enumerate(ids['icons']):
    im = Image.open(os.path.join(PROD, 'icon', a + '.png')).convert('RGBA')
    sheet.paste(im, ((i % cols) * 64, (i // cols) * 64))
sheet.save(os.path.join(site, 'img', 'icons.webp'), 'WEBP', quality=92, method=6)
print('icons', n, os.path.getsize(os.path.join(site, 'img', 'icons.webp')), sheet.size)
st = 0
for a in ids['splash']:
    im = Image.open(os.path.join(PROD, 'splash', a + '.png')).convert('RGB')
    o = os.path.join(site, 'img', 's', a + '.jpg'); im.save(o, 'JPEG', quality=80, optimize=True, progressive=True); st += os.path.getsize(o)
print('splash', len(ids['splash']), st)
et = 0
for a in ids['event']:
    im = Image.open(os.path.join(PROD, 'event', a + '.png')).convert('RGB')
    o = os.path.join(site, 'img', 'e', a + '.jpg'); im.save(o, 'JPEG', quality=84, optimize=True); et += os.path.getsize(o)
print('event', len(ids['event']), et)
print('corner pixel', Image.open(os.path.join(PROD, 'icon', ids['icons'][0] + '.png')).convert('RGBA').getpixel((0, 0)))
