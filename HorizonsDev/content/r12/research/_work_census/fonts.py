"""Free glyph cells in the LIVE game fonts (read only; same geometry as tools/core_units.py + content/r7/bonus_probe/font_patch.py)."""
import os
from PIL import Image

F = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets\res\Fonts"
SPEC = {"GameFont.tga": dict(pitch=21, cell=20, y0=72), "GameFont_75.tga": dict(pitch=17, cell=16, y0=56)}
CODE_BASE = 8475


def box(spec, code):
    r, c = divmod(code - CODE_BASE, 25)
    x0, y0 = c * spec['pitch'], spec['y0'] + r * spec['pitch']
    return x0, y0, x0 + spec['cell'], y0 + spec['cell']


def state(im, spec, code):
    px = list(im.crop(box(spec, code)).getdata())
    if all(v == (255, 255, 255, 255) for v in px):
        return 'white'
    if all(v[3] <= 24 for v in px):
        return 'empty'
    return 'used'


ims = {}
for fn, spec in SPEC.items():
    im = Image.open(os.path.join(F, fn)).convert('RGBA')
    ims[fn] = im
    print(fn, im.size, 'rows', (im.size[1] - spec['y0']) // spec['pitch'])


def both(code):
    s = [state(ims[fn], SPEC[fn], code) for fn in SPEC]
    return s[0] if s[0] == s[1] else '%s/%s' % tuple(s)


# negative bonus indexes -100..-1 = codes 8900-100 .. 8899 (rows 13-16)
free_neg = []
for i in range(-100, 0):
    row, col = 17 + i // 25, i % 25
    if row == 15 or (row == 16 and col < 8):
        continue
    if both(8900 + i) == 'empty':
        free_neg.append(i)
print('free negative bonus indexes (empty in both):', free_neg)
# positive bonus cells: last used and empty ones up to the texture end
H = min((ims[fn].size[1] - SPEC[fn]['y0']) // SPEC[fn]['pitch'] for fn in SPEC)
maxidx = (H - 17) * 25 - 1
used_pos = [i for i in range(0, maxidx + 1) if both(8900 + i) != 'empty']
emp = [i for i in range(0, maxidx + 1) if both(8900 + i) == 'empty']
print('bonus cells 0..%d: highest non-empty %d; empty cells %d: %s' % (maxidx, max(used_pos), len(emp), emp[:60]))
for kind, base in (('religion', 8550), ('corporation', 8650)):
    st = dict((t, (both(base + 2 * t), both(base + 2 * t + 1))) for t in range(50))
    free = [t for t, (a, b) in st.items() if a in ('white', 'empty') and b in ('white', 'empty')]
    print(kind, 'TGA indexes free (both cells white or empty in both fonts):', free)
prop = [(c, both(8775 + c)) for c in range(25)]
print('property row 12:', ' '.join('%d:%s' % (c, s[0]) for c, s in prop))
