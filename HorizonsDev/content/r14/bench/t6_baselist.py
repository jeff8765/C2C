"""T6 baseline list (r14-bench, 2026-12-06): every building of the installed game (core + modules, round 14 excluded) whose
PrereqTech is of era 2..7 (Classical .. Information), for the no-stage soak run: the same scan as round 14's list, so
that the AI's uptake of comparable installed content can be set beside round 14's.  Offline, read only.

    python -I t6_baselist.py     -> R14/bench/ref_base/r14_buildings.tsv (type, batch, prereq_tech, era, max_global, max_player, mapcat)
                                    + empty r14_civics.tsv / r14_techs.tsv (the scenario reads them)
"""
import os
import re

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
R14 = os.path.join(HZ, 'content', 'r14')
OUT = os.path.join(R14, 'bench', 'ref_base')
os.makedirs(OUT, exist_ok=True)
r14 = set(l.split('\t')[0] for l in list(open(os.path.join(R14, 'bench', 'ref', 'r14_buildings.tsv')))[1:])
era = {}
for l in list(open(os.path.join(HZ, 'bench', 'out', 'r14_T2a', 'tech_dump.tsv'), encoding='utf-8', errors='replace'))[1:]:
    x = l.split('\t')
    era[x[1]] = int(x[4])
files = []
for root, dn, fn in os.walk(os.path.join(MOD, 'Assets')):
    for f in fn:
        if f.endswith('BuildingInfos.xml'):
            files.append(os.path.join(root, f))
B = {}
for p in sorted(files):
    s = open(p, encoding='utf-8', errors='replace').read()
    for blk in re.findall(r'<BuildingInfo>(.*?)</BuildingInfo>', s, re.S):
        m = re.search(r'<Type>\s*(BUILDING_[A-Z0-9_]+)\s*</Type>', blk)
        if not m:
            continue
        t = m.group(1)
        if t in r14:
            continue
        d = B.setdefault(t, {'tech': '', 'mg': '-', 'mp': '-', 'mc': ''})
        m = re.search(r'<PrereqTech>\s*([A-Z0-9_]+)\s*</PrereqTech>', blk)
        if m and not d['tech']:
            d['tech'] = m.group(1)
        m = re.search(r'<iMaxGlobalInstances>\s*(-?\d+)', blk)
        if m and d['mg'] == '-':
            d['mg'] = m.group(1)
        m = re.search(r'<iMaxPlayerInstances>\s*(-?\d+)', blk)
        if m and d['mp'] == '-':
            d['mp'] = m.group(1)
        mc = re.findall(r'<MapCategoryType>\s*([A-Z_]+)\s*</MapCategoryType>', blk)
        if mc and not d['mc']:
            d['mc'] = ' '.join(mc)
rows = []
for t, d in sorted(B.items()):
    e = era.get(d['tech'], -1)
    if 2 <= e <= 7:
        rows.append([t, 'BASE', d['tech'], str(e), d['mg'], d['mp'], d['mc'] or 'MAPCATEGORY_EARTH'])
with open(os.path.join(OUT, 'r14_buildings.tsv'), 'w', encoding='ascii', errors='replace') as f:
    f.write('type\tbatch\tprereq_tech\tera\tmax_global\tmax_player\tmapcat\n')
    for r in rows:
        f.write('\t'.join(r) + '\n')
for n in ('r14_civics.tsv', 'r14_techs.tsv'):
    with open(os.path.join(OUT, n), 'w') as f:
        f.write('type\n')
from collections import Counter
print('buildings seen', len(B), 'files', len(files), 'listed (era 2..7)', len(rows), Counter(r[3] for r in rows))
