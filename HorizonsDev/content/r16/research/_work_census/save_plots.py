"""Plots of the save COPY: terrain census, the Sun, owners near it; team techs. Read only."""
import struct
import sys
import json
import re
import glob
import os
from collections import Counter, defaultdict

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa
import save_rows  # noqa

W = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16\research\_work_census"
ASSETS = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
path = sys.argv[1]
data = open(path, 'rb').read()
head = data[:c2csave._body_start(data)]
u = struct.unpack_from


def cmap(want):
    pos = 0
    while True:
        at = head.find(b'\xfd\xff\xff\xff', pos)
        if at < 0:
            return []
        ct, cnt = u('<ii', head, at + 4)
        if ct == want and 0 < cnt < 20000:
            out = []
            p = at + 12
            for _ in range(cnt):
                n = u('<i', head, p)[0]
                out.append(head[p + 4:p + 4 + n].decode('latin-1'))
                p += 4 + n
            return out
        pos = at + 4


FEAT, TERR, IMPR, BONUS, TECH = cmap(18), cmap(21), cmap(5), cmap(2), cmap(10)
raw = open(W + r"\raw_body.bin", 'rb').read()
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


plots = {}
for start, end in save_rows.objects(raw, 'CvPlot::write'):
    p = {}
    for name, t, off, n in save_rows.elements(raw, start, end, names):
        k = name.split('::')[-1]
        if k in ('m_iX', 'm_iY', 'm_ePlotType', 'm_eOwner', 'm_eTerrainType', 'm_eFeatureType', 'm_eBonusType',
                 'm_eImprovementType', 'm_iArea'):
            p[k] = val(t, off, n)
    plots[(p.get('m_iX'), p.get('m_iY'))] = p


def nm(lst, i):
    return lst[i] if i is not None and 0 <= i < len(lst) else None


grid = {}
for (x, y), p in plots.items():
    grid[(x, y)] = (nm(TERR, p.get('m_eTerrainType')), nm(FEAT, p.get('m_eFeatureType')),
                    nm(BONUS, p.get('m_eBonusType')), nm(IMPR, p.get('m_eImprovementType')),
                    p.get('m_eOwner', -1), p.get('m_ePlotType'))
json.dump({'%d,%d' % k: v for k, v in grid.items()}, open(W + r"\save_grid.json", 'w'))
tc = Counter(v[0] for v in grid.values())
print('plots', len(grid))
for t, c in tc.most_common():
    if not t or not t.startswith('TERRAIN_') or c < 0:
        continue
print(sorted(tc.items(), key=lambda a: -a[1]))
sun = [k for k, v in grid.items() if v[0] == 'TERRAIN_SUN']
print('sun plots', len(sun))
if sun:
    cx = sum(x for x, y in sun) / len(sun)
    cy = sum(y for x, y in sun) / len(sun)
    print('sun centre', cx, cy)
    sset = set(sun)
    ring = defaultdict(list)
    for (x, y), v in grid.items():
        if (x, y) in sset:
            continue
        d = min(max(abs(x - a), abs(y - b)) for a, b in sun)
        if d <= 3:
            ring[d].append((x, y))
    for d in sorted(ring):
        c = Counter(grid[k][0] for k in ring[d])
        own = Counter(grid[k][4] for k in ring[d])
        f = Counter(grid[k][1] for k in ring[d])
        b = Counter(grid[k][2] for k in ring[d])
        im = Counter(grid[k][3] for k in ring[d])
        print('ring d=%d n=%d terr=%s owners=%s feat=%s bonus=%s impr=%s' % (d, len(ring[d]), dict(c), dict(own), dict(f), dict(b), dict(im)))

# team techs
for start, end in save_rows.objects(raw, 'CvTeam::write')[:3]:
    for name, t, off, n in save_rows.elements(raw, start, end, names):
        if name.endswith('m_pabHasTech') or name.endswith('m_abHasTech'):
            ct, cnt = u('<ii', raw, off)
            bits = raw[off + 8:off + 8 + cnt]
            has = [TECH[i] for i, b in enumerate(bits) if b]
            json.dump(has, open(W + r"\team_techs_%d.json" % start, 'w'))
            print('team obj at', start, 'techs', len(has))
            break
