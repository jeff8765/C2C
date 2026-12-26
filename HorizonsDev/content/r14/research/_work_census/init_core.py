"""Round 13: CvInitCore / CvMap settings from a save COPY (the uncompressed head, walked with c2csave.Parser).  Read only.
    python -I init_core.py <save copy>
"""
import struct
import sys

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa: E402

path = sys.argv[1]
data = open(path, 'rb').read()
head = data[:c2csave._body_start(data)]
u = struct.unpack_from


def class_maps(buf):
    CM = {}
    pos = 0
    while True:
        at = buf.find(b'\xfd\xff\xff\xff', pos)
        if at < 0:
            return CM
        ct, cnt = u('<ii', buf, at + 4)
        if 0 <= ct < 200 and 0 < cnt < 20000 and ct not in CM:
            lst = []
            p = at + 12
            ok = True
            for _ in range(cnt):
                n = u('<i', buf, p)[0]
                if not 0 < n < 200:
                    ok = False
                    break
                lst.append(buf[p + 4:p + 4 + n].decode('latin-1'))
                p += 4 + n
            if ok:
                CM[ct] = lst
        pos = at + 4


CM = class_maps(head)


def show(raw, label):
    P = c2csave.Parser(raw, {})
    for ev in P.events():
        if ev[0] != 'elem':
            continue
        _, nm, t, pos, size, off = ev
        if not (nm.startswith('CvInitCore::') or nm.startswith('CvMap::') or nm.startswith('CvGame::m_iElapsed')):
            continue
        if t == 32:
            ct, i = u('<ii', raw, off)
            lst = CM.get(ct, [])
            v = lst[i] if 0 <= i < len(lst) else (ct, i)
        elif t in (33, 34):
            ct, cnt = u('<ii', raw, off)
            lst = CM.get(ct, [])
            vals = list(u('<%di' % cnt, raw, off + 8)) if t == 33 else list(raw[off + 8:off + 8 + cnt])
            if nm.endswith(('m_abOptions', 'm_abVictories', 'm_abMPOptions')):
                v = [lst[i] if i < len(lst) else i for i, x in enumerate(vals) if x]
            else:
                v = ('class %d (%s...)' % (ct, lst[0] if lst else '?'), vals[:24])
        elif t == 35:
            ct, cnt = u('<ii', raw, off)
            lst = CM.get(ct, [])
            vals = list(u('<%di' % cnt, raw, off + 8))
            v = [lst[i] if 0 <= i < len(lst) else i for i in vals[:24]]
        elif t in (26, 29):
            cnt = u('<i', raw, off)[0]
            v = raw[off + 4:off + 4 + 2 * max(cnt, 0)].decode('utf-16-le', 'replace')[:80]
        elif t in (27, 28):
            cnt = u('<i', raw, off)[0]
            v = raw[off + 4:off + 4 + max(cnt, 0)].decode('latin-1')[:80]
        elif t in c2csave.ARRAY:
            cnt = u('<i', raw, off)[0]
            w = c2csave.ARRAY[t]
            v = list(raw[off + 4:off + 4 + min(cnt, 24)]) if w == 1 else list(u('<%di' % min(cnt, 24), raw, off + 4)) if w == 4 else '?'
        elif c2csave.FIXED.get(t) == 1:
            v = raw[off]
        elif c2csave.FIXED.get(t) == 4:
            v = u('<i', raw, off)[0]
        else:
            v = '<t%d n%d>' % (t, size)
        print(label, nm, str(v).encode('ascii', 'replace').decode()[:3000])


show(head, 'HEAD')
