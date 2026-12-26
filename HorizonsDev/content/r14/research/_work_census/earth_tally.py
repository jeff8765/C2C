"""Round 13: tally of Earth plots (terrain / feature / plot type) from world_facts' plot read.  Read only.
Earth = plots inside the ORBIT ring box (x, y 29..134) whose terrain is not a space / Moon terrain.
    python -I earth_tally.py <save copy> <out.tsv>
"""
import collections
import sys

sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
SAVE, OUT = sys.argv[1], sys.argv[2]
import runpy  # noqa: E402

# reuse world_facts' plot reading without its json dump: re-implement the minimal part
import struct  # noqa: E402
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa: E402
import save_rows  # noqa: E402

data = open(SAVE, 'rb').read()
head = data[:c2csave._body_start(data)]


def cmap(prefix):
    pos = 0
    while True:
        at = head.find(b'\xfd\xff\xff\xff', pos)
        if at < 0:
            return []
        ct, cnt = struct.unpack_from('<ii', head, at + 4)
        if 0 < cnt < 20000:
            n = struct.unpack_from('<i', head, at + 12)[0]
            if 0 < n < 200 and head[at + 16:at + 16 + n].decode('latin-1').startswith(prefix):
                lst = []
                p = at + 12
                for _ in range(cnt):
                    n = struct.unpack_from('<i', head, p)[0]
                    lst.append(head[p + 4:p + 4 + n].decode('latin-1'))
                    p += 4 + n
                return lst
        pos = at + 4


TERR, FEAT, IMPR = cmap('TERRAIN_'), cmap('FEATURE_'), cmap('IMPROVEMENT_')
raw = c2csave.raw_body(SAVE)
names = save_rows.all_names(SAVE, raw)
u = struct.unpack_from
SPACE = ('SOLAR', 'CISLUNAR', 'ORBIT', 'LUNAR', 'TRANSNEPTUNIAN', 'KUIPER', 'ASTEROID')
want = ('m_iX', 'm_iY', 'm_ePlotType', 'm_eTerrainType', 'm_eFeatureType', 'm_eOwner', 'm_eImprovementType')
plots = []
for start, end in save_rows.objects(raw, 'CvPlot::write'):
    p = {}
    for nm, t, off, n in save_rows.elements(raw, start, end, names):
        k = nm.split('::')[-1]
        if k in want and k not in p:
            if t == 32:
                p[k] = u('<i', raw, off + 4)[0]
            elif n == 1:
                p[k] = u('<b', raw, off)[0]
            elif n == 2:
                p[k] = u('<h', raw, off)[0]
            elif n == 4:
                p[k] = u('<i', raw, off)[0]
    plots.append(p)


def nm(lst, i, dflt='NONE'):
    return lst[i] if isinstance(i, int) and 0 <= i < len(lst) else dflt


earth = []
for p in plots:
    x, y = p.get('m_iX', -1), p.get('m_iY', -1)
    tn = nm(TERR, p.get('m_eTerrainType', -1), '?')
    if not (29 <= x <= 134 and 29 <= y <= 134) or any(s in tn for s in SPACE):
        continue
    earth.append((x, y, tn, nm(FEAT, p.get('m_eFeatureType', -1)), p.get('m_ePlotType', 'absent'), p.get('m_eOwner', -1),
                  nm(IMPR, p.get('m_eImprovementType', -1))))
pt = collections.Counter(e[4] for e in earth)
water = set(t for t in TERR if any(s in t for s in ('OCEAN', 'COAST', 'SEA', 'LAKE')) and 'SHORE' not in t)
land = [e for e in earth if e[2] not in water]
wat = [e for e in earth if e[2] in water]
with open(OUT, 'w') as f:
    f.write('group\tterrain\tfeature\tplots\towned_by_player0\n')
    c = collections.Counter((e[2], e[3]) for e in land)
    o = collections.Counter((e[2], e[3]) for e in land if e[5] == 0)
    for (t, fe), n in sorted(c.items(), key=lambda kv: (kv[0][0], -kv[1])):
        f.write('land\t%s\t%s\t%d\t%d\n' % (t, fe, n, o[(t, fe)]))
    c = collections.Counter((e[2], e[3]) for e in wat)
    o = collections.Counter((e[2], e[3]) for e in wat if e[5] == 0)
    for (t, fe), n in sorted(c.items(), key=lambda kv: (kv[0][0], -kv[1])):
        f.write('water\t%s\t%s\t%d\t%d\n' % (t, fe, n, o[(t, fe)]))
print('earth plots', len(earth), 'land', len(land), 'water', len(wat), 'plot types', dict(pt))
print('land by terrain', collections.Counter(e[2] for e in land).most_common())
print('land owned by player 0', sum(1 for e in land if e[5] == 0), 'any owner', sum(1 for e in land if e[5] >= 0))
print('features on land', collections.Counter(e[3] for e in land).most_common(25))
print('features on water', collections.Counter(e[3] for e in wat).most_common(10))
print('y range of earth', min(e[1] for e in earth), max(e[1] for e in earth), 'x', min(e[0] for e in earth), max(e[0] for e in earth))
