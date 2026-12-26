"""Round 13: era -> column table, best AI, per-column counts, budget projection at the measured pace.  Read only.
    python -I frontier_extra.py   (reads out/save_techs_r13.tsv, out/save.json, the save copy)
"""
import collections
import json
import struct
import sys

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa: E402

rows = [l.rstrip('\n').split('\t') for l in open('out/save_techs_r13.tsv')][1:]
T = {}
for r in rows:
    T[r[0]] = dict(name=r[1], col=int(r[2]), era=r[4], hz=r[5] == '1', dis=r[6] == '1', has=r[7] == '1', cost=int(r[10]))
en = dict((k, v) for k, v in T.items() if not v['dis'] and k != 'TECH_DUMMY')
# era table
eras = collections.OrderedDict()
for k, v in sorted(en.items(), key=lambda kv: kv[1]['col']):
    e = eras.setdefault(v['era'], [999, -1, 0])
    e[0] = min(e[0], v['col'])
    e[1] = max(e[1], v['col'])
    e[2] += 1
maj = {}
bycol = collections.defaultdict(collections.Counter)
for v in en.values():
    bycol[v['col']][v['era']] += 1
for c, cnt in bycol.items():
    maj[c] = cnt.most_common(1)[0][0]
mrange = collections.OrderedDict()
for c in sorted(maj):
    m = mrange.setdefault(maj[c], [c, c])
    m[1] = c
print('ERA strict(min,max,n) | majority-column range')
for e, (a, b, n) in eras.items():
    print('E\t%s\t%d\t%d\t%d\t%s' % (e, a, b, n, mrange.get(e)))
mixed = [(c, dict(bycol[c])) for c in sorted(bycol) if len(bycol[c]) > 1]
print('mixed columns', mixed[:30])
# best AI
S = json.load(open('out/save.json'))
data = open('../save_copy_r13/newest.CivBeyondSwordSave', 'rb').read()
head = data[:c2csave._body_start(data)]
pos = 0
cmap = []
while True:
    at = head.find(b'\xfd\xff\xff\xff', pos)
    ct, cnt = struct.unpack_from('<ii', head, at + 4)
    if ct == 10:
        p = at + 12
        for _ in range(cnt):
            n = struct.unpack_from('<i', head, p)[0]
            cmap.append(head[p + 4:p + 4 + n].decode('latin-1'))
            p += 4 + n
        break
    pos = at + 4
for ti in (9, 6, 2, 8, 13):
    hs = [cmap[j] for j, v in enumerate(S['teams'][ti]['m_pabHasTech']['v']) if v]
    pc = collections.Counter(T[t]['col'] for t in hs if t in T)
    top = sorted((t for t in hs if t in T), key=lambda t: -T[t]['col'])[:12]
    full = 0
    for c in range(0, 40):
        if all(T[t]['has'] or True for t in []):
            pass
    print('TEAM', ti, len(hs), 'techs; per col', dict(sorted(pc.items())), 'top', [(t, T[t]['col']) for t in top])
    if ti == 9:
        open('out/best_ai_team9.txt', 'w').write('\n'.join('%d\t%s\t%s' % (T[t]['col'], t, T[t]['name']) for t in sorted(hs, key=lambda t: (T[t]['col'], t)) if t in T))
# columns 30-40 detail
for c in range(30, 41):
    ts = [k for k, v in en.items() if v['col'] == c]
    print('C', c, len(ts), sum(T[t]['has'] for t in ts), sum(T[t]['hz'] for t in ts), sorted(T[t]['cost'] for t in ts)[:1])
