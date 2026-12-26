# Writes the page's pictures from the painted art. images.json (written by build_data.py) lists only pictures whose
# source file exists, in the order the page expects; the icon sprite uses exactly that order, so the icon indices in
# data.json and the sprite always agree. Run build_data.py first whenever new art has been painted.
import os, sys, json
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
PROD = sys.argv[1]
ids = json.load(open(os.path.join(HERE, 'images.json')))
# round 9: --keep=<older images.json> leaves every sheet and icon atlas alone whose layout is the same there and whose file
# exists (the published files of the earlier rounds stay byte for byte; only new or changed sheets are drawn)
KEEP = next((json.load(open(a.split('=', 1)[1])) for a in sys.argv[2:] if a.startswith('--keep=')), None)
def kept(out, same):
    if KEEP is not None and same and os.path.exists(out):
        print('kept', os.path.relpath(out, site)); return True
    return False
site = os.path.join(HERE, 'site')
os.makedirs(os.path.join(site, 'img'), exist_ok=True)   # round 8: no single picture files any more, only sheets

def stale(src, out):
    return not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src)

# round 8: the icons go into atlases of ids['iconAtlas'] icons each (img/ic/<n>.webp), 16 columns of 64 x 64, in the
# order of ids['icons'] (the page finds icon i in atlas i // per at cell i % per)
cols = 16; n = len(ids['icons']); per = ids['iconAtlas']
os.makedirs(os.path.join(site, 'img', 'ic'), exist_ok=True)
for k in range((n + per - 1) // per):
    part = ids['icons'][k * per:(k + 1) * per]; rows = max(1, (len(part) + cols - 1) // cols)
    if kept(os.path.join(site, 'img', 'ic', '%d.webp' % k), KEEP is not None and KEEP['icons'][k * per:(k + 1) * per] == part): continue
    sheet = Image.new('RGBA', (cols * 64, rows * 64), (0, 0, 0, 0))
    for i, a in enumerate(part):
        im = Image.open(os.path.join(PROD, 'icon', a + '.png')).convert('RGBA')
        if im.size != (64, 64): im = im.resize((64, 64), Image.LANCZOS)
        sheet.paste(im, ((i % cols) * 64, (i // cols) * 64))
    out = os.path.join(site, 'img', 'ic', '%d.webp' % k)
    sheet.save(out, 'WEBP', quality=92, method=6)
    print('icons', k, len(part), os.path.getsize(out), sheet.size)

def batch(kind, sub, ext, save):
    tot = 0; done = 0
    for a in ids.get(kind, []):
        src = os.path.join(PROD, kind, a + '.png'); out = os.path.join(site, 'img', sub, a + ext)
        if stale(src, out):
            save(Image.open(src), out); done += 1
        tot += os.path.getsize(out)
    print(kind, len(ids.get(kind, [])), 'written', done, 'bytes', tot)

batch('splash', 's', '.jpg', lambda im, o: im.convert('RGB').save(o, 'JPEG', quality=80, optimize=True, progressive=True))
batch('event', 'e', '.jpg', lambda im, o: im.convert('RGB').save(o, 'JPEG', quality=84, optimize=True))
batch('portrait', 'p', '.jpg', lambda im, o: im.convert('RGB').save(o, 'JPEG', quality=84, optimize=True, progressive=True))

def flag(im, o):
    """Flags are painted as a white emblem on black. Export white on transparent (alpha = brightness), so the page can
    put the emblem on the civilization's own colours with CSS. A source that already has transparency keeps it."""
    im = im.convert('RGBA')
    alpha = im.getchannel('A')
    if alpha.getextrema()[0] == 255:   # opaque source: brightness becomes the alpha
        alpha = im.convert('L')
    white = Image.new('RGBA', im.size, (255, 255, 255, 0))
    white.putalpha(alpha)
    white.save(o, 'PNG', optimize=True)
batch('flag', 'f', '.png', flag)

# ---- round 6: sheets (images.json 'sheets', laid out by build_data.py; the page reads the same layout from data.json)
ART3D = os.path.join(os.path.dirname(os.path.abspath(PROD)), '..', 'art3d', 'out')
BG = (30, 32, 36)   # the background of the modelling toolkit's review pictures
def render_cell(aid, size):
    """The oblique view (top-left panel) of the toolkit's *_alone.png review picture, cut around the model: the panel is
    found as the area that is not the review sheet's plain background, and its centre is cut at the cell's aspect."""
    from PIL import ImageChops
    im = Image.open(os.path.join(ART3D, aid, aid + '_alone.png')).convert('RGB')
    W, H = im.size
    quad = im.crop((0, 0, W * 3 // 5, H * 3 // 5))
    mask = ImageChops.difference(quad, Image.new('RGB', quad.size, BG)).convert('L').point(lambda v: 255 if v > 12 else 0)
    # the panel: the largest run of rows and columns that are mostly not background (labels are thin and short)
    w_, h_ = quad.size; px = mask.load()
    rows = [y for y in range(h_) if sum(1 for x in range(0, w_, 4) if px[x, y]) > w_ // 8]
    cols = [x for x in range(w_) if sum(1 for y in range(0, h_, 4) if px[x, y]) > h_ // 8]
    x0, x1, y0, y1 = min(cols), max(cols), min(rows), max(rows)
    cw = int((x1 - x0) * 0.62); ch = cw * size[1] // size[0]
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    box = (cx - cw // 2, max(y0, cy - ch // 2), cx - cw // 2 + cw, max(y0, cy - ch // 2) + ch)
    return im.crop(box).resize(size, Image.LANCZOS)
def flag_rgba(im):
    im = im.convert('RGBA'); alpha = im.getchannel('A')
    if alpha.getextrema()[0] == 255: alpha = im.convert('L')
    white = Image.new('RGBA', im.size, (255, 255, 255, 0)); white.putalpha(alpha); return white
os.makedirs(os.path.join(site, 'img', 'r6'), exist_ok=True)
for key, s in ids.get('sheets', {}).items():
    cw, ch = s['cell']; n = len(s['ids']); cols = s['cols']; rows = (n + cols - 1) // cols
    if kept(os.path.join(site, *s['file'].split('/')), KEEP is not None and KEEP.get('sheets', {}).get(key) == s): continue
    sheet = Image.new('RGBA', (cw * min(n, cols), ch * rows), (0, 0, 0, 0))
    for i, aid in enumerate(s['ids']):
        if s['kind'] == 'render': im = render_cell(aid, (cw, ch))
        elif s['kind'] == 'ingame':   # a game frame (1600 x 900), the same crop for every wonder
            im = Image.open(s['src'][aid]).convert('RGB')
            if im.size != (1600, 900): raise SystemExit('%s: the screenshot %s is %s, not 1600 x 900' % (aid, s['src'][aid], im.size))
            im = im.crop(tuple(s['crop'])).resize((cw, ch), Image.LANCZOS)
        elif s['kind'] == 'flag': im = flag_rgba(Image.open(os.path.join(PROD, 'flag', aid + '.png')))
        elif s['kind'] == 'button': im = Image.open(s['src'][aid]).convert('RGBA')   # round 10: the game's own buttons (catalog\r10_buttons)
        else: im = Image.open(os.path.join(PROD, s['kind'], aid + '.png')).convert('RGBA')
        if im.size != (cw, ch): im = im.resize((cw, ch), Image.LANCZOS)
        sheet.paste(im, ((i % cols) * cw, (i // cols) * ch))
    out = os.path.join(site, *s['file'].split('/'))
    os.makedirs(os.path.dirname(out), exist_ok=True)   # round 7: img/r7
    if s['kind'] in ('glyph', 'button'):   # round 7 (round 10: its buttons keep their transparency too): the resources' font glyphs keep their transparency, losslessly (a few hundred bytes)
        sheet.save(out, 'WEBP', lossless=True, method=6)
        print('sheet', key, s['file'], n, sheet.size, os.path.getsize(out))
        continue
    if s['kind'] != 'flag': sheet = sheet.convert('RGB')
    sheet.save(out, 'WEBP', quality=s.get('q', 82 if s['kind'] in ('splash', 'render', 'portrait', 'ingame') else 88), method=6)
    print('sheet', key, s['file'], n, sheet.size, os.path.getsize(out))
if ids['icons']:
    print('corner pixel', Image.open(os.path.join(PROD, 'icon', ids['icons'][0] + '.png')).convert('RGBA').getpixel((0, 0)))
