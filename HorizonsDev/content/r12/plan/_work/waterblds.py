"""r12-design: buildings behind bRiver / bWater(iMinAreaSize 0) / bFreshWater, joined with the census effect column.
python -I waterblds.py  -> water_buildings.tsv"""
import os
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as cm  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
leaves, _ = cm.module_leaf_dirs('listed')


def files_for(suffix):
    suf = suffix.lower()
    core = []
    for base, dirs, files in os.walk(cm.XML):
        if 'Schema' in base or 'GameText' in base:
            continue
        for f in files:
            if f.lower().endswith(suf):
                core.append(os.path.join(base, f))
    core.sort(key=lambda p: (0 if os.path.basename(p).lower() == suf else 1, p.upper()))
    mods = []
    for d in leaves:
        mods += [p for p in cm.files_matching(d, suffix) if p.lower().endswith(suf)]
    return core + mods


BL = cm.load_infos(files_for('CIV4BuildingInfos.xml'), 'BuildingInfo')[0]
cen = {}
with open(os.path.join(HZ, 'content', 'r12', 'research', '_work_census', 'cen', 'buildings_all.tsv'), encoding='utf-8') as f:
    head = next(f).rstrip('\n').split('\t')
    for l in f:
        p = l.rstrip('\n').split('\t')
        cen[p[0]] = dict(zip(head, p))
rows = []
for t, e in BL.items():
    def b(tag):
        try:
            return int(e.get(tag) or 0)
        except ValueError:
            return 0
    w, r, fw = b('bWater'), b('bRiver'), b('bFreshWater')
    if not (w or r or fw):
        continue
    c = cen.get(t)
    if not c or c['status'] != 'live':
        continue
    try:
        cost = int(c['cost'])
    except ValueError:
        cost = 0
    if cost <= 0:
        continue
    mas = e.get('iMinAreaSize') or '0'
    req = '+'.join(x for x, y in (('river', r), ('coast%s' % mas, w), ('fresh', fw)) if y)
    rows.append((int(c['col'] or 0), req, c['kind'], t, c['name'], c['cost'], c['src'], c['needs'], c['effect']))
rows.sort()
with open(os.path.join(OUT, 'water_buildings.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('col\treq\tkind\ttype\tname\tcost\tsrc\tneeds\teffect\n')
    for r in rows:
        f.write('\t'.join(str(x) for x in r) + '\n')
print(len(rows))
