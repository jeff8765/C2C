import json, os, sys, collections
sys.path.insert(0, '.')
import fpk, ddsio
from PIL import Image
cat = json.load(open('fpk_catalog.json', encoding='utf-8'))
def hdr(k):
    p, s, o = cat[k]
    with open(p, 'rb') as f:
        f.seek(o); b = f.read(128)
    h = ddsio.read_header(b)
    return h['w'], h['h'], h['fourcc'], h['bitcount'], h['mips'], s
ev = sorted(k for k in cat if k.startswith('art/event_images/'))
c = collections.Counter(hdr(k)[:5] for k in ev)
print('EVENT IMAGES', len(ev)); [print('  ', v, k) for k, v in c.most_common(8)]
mv = sorted(k for k in cat if '/movies/' in k)
c = collections.Counter(hdr(k)[:5] for k in mv)
print('MOVIE IMAGES', len(mv)); [print('  ', v, k) for k, v in c.most_common(10)]
c = collections.Counter('/'.join(k.split('/')[:4]) for k in mv)
print(c.most_common(12))
print([k for k in mv if 'wonder' in k][:12])
# loose movie files
mod = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets\art\movies"
for root, ds, fs in os.walk(mod):
    for fn in fs[:400]:
        p = os.path.join(root, fn)
        b = open(p, 'rb').read(128)
        try:
            h = ddsio.read_header(b)
            print('LOOSE', os.path.relpath(p, mod), h['w'], h['h'], h['fourcc'], h['bitcount'], h['mips'], os.path.getsize(p))
        except Exception as e:
            print('LOOSE', os.path.relpath(p, mod), 'not dds', os.path.getsize(p))
# extract samples
os.makedirs('samples', exist_ok=True)
picks = ev[:1] + [k for k in ev if 'dinoattack' in k] + [k for k in mv if 'pyramid' in k][:1] + [k for k in mv if 'stonehenge' in k][:1] + [k for k in mv if 'eiffel' in k][:1] + [k for k in mv if 'orbital' in k][:1]
for k in picks:
    p, s, o = cat[k]
    data = fpk.extract(p, (s, o))
    im, h = ddsio.load(data)
    out = os.path.join('samples', k.replace('/', '__').replace('.dds', '.png'))
    im.convert('RGB').save(out)
    print('saved', out, im.size)
