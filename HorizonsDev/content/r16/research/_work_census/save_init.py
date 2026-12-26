"""InitCore settings, techs of each team, plots near the Sun. Read only, from the save COPY."""
import struct
import sys
import re
from collections import Counter, defaultdict

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa
import save_rows  # noqa

W = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16\research\_work_census"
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
raw = head if len(sys.argv) > 2 else open(W + r"\raw_body.bin", 'rb').read()
names = save_rows.all_names(path, raw)


def walk(start, end):
    """like save_rows.elements but yields every depth with the current object path"""
    u32 = struct.Struct('<i').unpack_from
    pos = start
    stack = []
    while pos < end - 3:
        ident = u32(raw, pos)[0]
        if ident == -1:
            nlen = raw[pos + 12]
            pos += 13 + nlen
            continue
        if ident == -3:
            ct, cnt = u('<ii', raw, pos + 4)
            p = pos + 12
            for _ in range(cnt):
                p += 4 + u32(raw, p)[0]
            pos = p
            continue
        if ident == -2:
            nl = raw[pos + 5]
            if raw[pos + 4] == 1:
                stack.append(raw[pos + 6:pos + 6 + nl].decode('latin-1'))
            elif stack:
                stack.pop()
            pos += 6 + nl
            continue
        if ident in names:
            name, t = names[ident]
            p = pos + 4
            if t in c2csave.FIXED:
                p += c2csave.FIXED[t]
            elif t in c2csave.ARRAY:
                p += 4 + u32(raw, p)[0] * c2csave.ARRAY[t]
            elif t in (27, 28):
                p += 4 + max(0, u32(raw, p)[0])
            elif t in (26, 29):
                p += 4 + 2 * max(0, u32(raw, p)[0])
            elif t == 32:
                p += 8
            elif t == 33:
                p += 8 + 4 * u32(raw, p + 4)[0]
            elif t == 34:
                p += 8 + u32(raw, p + 4)[0]
            elif t == 36:
                p += 8 + 8 * u32(raw, p + 4)[0]
            elif t == 35:
                cnt = u32(raw, p + 4)[0]
                p4 = p + 8 + 4 * cnt
                p = p4
            else:
                p = None
            if p is not None and pos < p <= end:
                yield stack[-1] if stack else '', name, t, pos + 4, p - pos - 4
                pos = p
                continue
        pos += 1


out = []
for obj, name, t, off, n in walk(0, 3000000):
    if name.startswith('CvInitCore::'):
        if t == 10:
            v = u('<i', raw, off)[0]
        elif t == 32:
            v = u('<ii', raw, off)
        elif t == 34:
            ct, cnt = u('<ii', raw, off)
            bits = raw[off + 8:off + 8 + cnt]
            lst = CM.get(ct, [])
            v = [lst[i] if i < len(lst) else i for i, b in enumerate(bits) if b]
        elif t in (26, 29):
            cnt = u('<i', raw, off)[0]
            v = raw[off + 4:off + 4 + 2 * cnt].decode('utf-16-le', 'replace')
        elif t in (27, 28):
            cnt = u('<i', raw, off)[0]
            v = raw[off + 4:off + 4 + cnt].decode('latin-1', 'replace')
        elif t == 12:
            cnt = u('<i', raw, off)[0]
            v = list(u('<%di' % cnt, raw, off + 4))[:40]
        elif t == 5:
            cnt = u('<i', raw, off)[0]
            v = list(raw[off + 4:off + 4 + cnt])
        else:
            v = '?'
        out.append('%s %s t=%d %r' % (obj, name, t, v))
open(W + r"\save_initcore.txt", 'w', encoding='utf-8').write('\n'.join(out))
print(len(out))
