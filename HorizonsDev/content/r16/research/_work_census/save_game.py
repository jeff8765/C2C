"""Read the save COPY: game settings, map, Sun plots, owners near the Sun. Read only."""
import struct
import sys
import json
from collections import Counter

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa
import save_rows  # noqa

OUT = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16\research\_work_census"
path = sys.argv[1]
data = open(path, 'rb').read()
head = data[:c2csave._body_start(data)]
u = struct.unpack_from


def class_maps():
    res = {}
    pos = 0
    while True:
        at = head.find(b'\xfd\xff\xff\xff', pos)
        if at < 0:
            return res
        ct, cnt = u('<ii', head, at + 4)
        if 0 < cnt < 20000 and ct not in res:
            out = []
            p = at + 12
            ok = True
            for _ in range(cnt):
                n = u('<i', head, p)[0]
                if not (0 < n < 200):
                    ok = False
                    break
                out.append(head[p + 4:p + 4 + n].decode('latin-1'))
                p += 4 + n
            if ok:
                res[ct] = out
        pos = at + 4


CM = class_maps()
raw = c2csave.raw_body(path)
names = save_rows.all_names(path, raw)


def val(t, off, n):
    if n == 1:
        return u('<b', raw, off)[0]
    if n == 2:
        return u('<h', raw, off)[0]
    if n == 4:
        return u('<i', raw, off)[0]
    if t == 32:
        return u('<i', raw, off + 4)[0]
    return None


# class map ids -> first entries, to identify them
with open(OUT + r"\save_classmaps.txt", 'w') as f:
    for ct, lst in sorted(CM.items()):
        f.write('%d %d %s ... %s\n' % (ct, len(lst), lst[:3], lst[-2:]))

# which object classes exist
cls = Counter()
for nm in names.values() if isinstance(names, dict) else names:
    pass
objs = Counter()
import re
for m in re.finditer(rb'\xfe\xff\xff\xff\x01(.)([\x20-\x7e]+)', raw[:2000000]):
    pass

# dump top-level scalar elements of CvGame / CvInitCore / CvMap
for cname in ('CvInitCore::write', 'CvGame::write', 'CvMap::write'):
    try:
        lst = list(save_rows.objects(raw, cname))
    except Exception as e:
        print(cname, 'ERR', e)
        continue
    print(cname, len(lst))
    if not lst:
        continue
    start, end = lst[0]
    rows = []
    for name, t, off, n in save_rows.elements(raw, start, end, names):
        v = val(t, off, n)
        if t in (26, 27, 28, 29):
            try:
                cnt = u('<i', raw, off)[0]
                if t in (26, 29):
                    v = raw[off + 4:off + 4 + 2 * cnt].decode('utf-16-le', 'replace')
                else:
                    v = raw[off + 4:off + 4 + cnt].decode('latin-1')
            except Exception:
                pass
        if t == 32:
            v = ('enum', u('<i', raw, off)[0], u('<i', raw, off + 4)[0])
        rows.append('%s t=%d n=%d v=%r' % (name, t, n, v))
    with open(OUT + r"\save_%s.txt" % cname.split(':')[0], 'w', encoding='utf-8') as f:
        f.write('\n'.join(rows))
print('done')
