# -*- coding: ascii -*-
"""Read-only check of batch FS against its plan rows (content/r17/research/thin_techs_r17.tsv):
every plan row has at least `need` staged buildings homed on it; every staged PrereqTech is a plan tech of FS;
wonder share, production share (ordinary), text keys present.   python -B verify_fs.py"""
import csv
import io
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R17 = os.path.dirname(os.path.dirname(ROOT))
plan = {}
with io.open(os.path.join(R17, 'research', 'thin_techs_r17.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if r.get('batch') == 'FS':
            plan[r['tech']] = int(r['need'])
x = ET.parse(os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_FS_CIV4BuildingInfos.xml')).getroot()
for _el in x.iter():
    _el.tag = _el.tag.split('}')[-1]
keys = set(e.text for e in ET.parse(os.path.join(ROOT, 'XML', 'GameText', 'Modules', 'Horizons',
                                                  'Horizons_FS_CIV4GameText.xml')).getroot().iter()
            if e.tag.split('}')[-1] == 'Tag')
homed, faults, kinds, prod = {}, [], {'REG': 0, 'NW': 0, 'WW': 0}, 0
for b in x.iter('BuildingInfo'):
    t = b.findtext('Type')
    tech = b.findtext('PrereqTech')
    kind = 'WW' if b.find('iMaxGlobalInstances') is not None else 'NW' if b.find('iMaxPlayerInstances') is not None \
        else 'REG'
    kinds[kind] += 1
    if tech not in plan:
        faults.append('%s: PrereqTech %s is not a plan tech of FS' % (t, tech))
    homed.setdefault(tech, []).append(t)
    yc = [int(v.text) for v in b.findall('YieldChanges/iYield')]
    if kind == 'REG' and len(yc) > 1 and yc[1] > 0:
        prod += 1
    for k in ('TXT_KEY_' + t, 'TXT_KEY_' + t + '_PEDIA', 'TXT_KEY_' + t + '_STRATEGY'):
        if k not in keys:
            faults.append('%s: text key %s missing' % (t, k))
for tech, need in sorted(plan.items()):
    n = len(homed.get(tech, []))
    if n < need:
        faults.append('%s: %d homed, need %d' % (tech, n, need))
total = sum(kinds.values())
print('plan rows %d, need %d, staged %d %s; wonders %d of %d (%.2f); production %d of %d ordinary (%.2f)' % (
    len(plan), sum(plan.values()), total, kinds, kinds['NW'] + kinds['WW'], total,
    (kinds['NW'] + kinds['WW']) / float(total), prod, kinds['REG'], prod / float(kinds['REG'])))
for f in faults:
    print('FAULT', f)
print('VERIFY FS: %d fault(s)' % len(faults))
sys.exit(1 if faults else 0)
