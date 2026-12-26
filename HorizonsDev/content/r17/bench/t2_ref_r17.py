"""T2 reference (r17-bench, 2026-12-19): what the staged XML of round 17 defines, for the in-game census (offline, read only).

    python -B t2_ref_r17.py      -> R17/bench/ref/r17_buildings.tsv (+ prints the counts and the plan check)

Source: HZ\\staging\\<B> (the mirror the test stage installs; = content\\r17\\staging\\<B> byte for byte).
Plan: content\\r17\\research\\thin_techs_r17.tsv (batch, tech, need).
"""
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R17))
STG = os.path.join(HZ, 'staging')
OUT = os.path.join(HERE, 'ref')
BATCHES = ['FP', 'FQ', 'FH', 'FL', 'FM', 'FR', 'FI', 'FT', 'FU', 'FO', 'FS']


def strip(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def txt(el, tag):
    x = el.find(tag)
    return (x.text or '').strip() if x is not None and x.text else ''


plan = defaultdict(dict)
hdr = None
for line in open(os.path.join(R17, 'research', 'thin_techs_r17.tsv'), encoding='utf-8'):
    f = line.rstrip('\n').split('\t')
    if hdr is None:
        hdr = f
        continue
    r = dict(zip(hdr, f))
    plan[r['batch']][r['tech']] = r

rows = []
for b in BATCHES:
    d = os.path.join(STG, b, 'Modules', 'Horizons')
    art = {}
    ap = os.path.join(d, 'Horizons_%s_CIV4ArtDefines_Building.xml' % b)
    for el in strip(ET.parse(ap).getroot()).iter('BuildingArtInfo'):
        art[txt(el, 'Type')] = txt(el, 'Button')
    root = strip(ET.parse(os.path.join(d, 'Horizons_%s_CIV4BuildingInfos.xml' % b)).getroot())
    for el in root.iter('BuildingInfo'):
        ty = txt(el, 'Type')
        mg = txt(el, 'iMaxGlobalInstances') or '-'
        mp = txt(el, 'iMaxPlayerInstances') or '-'
        kind = 'WW' if mg == '1' else ('NW' if mp == '1' else 'ORD')
        techs = ' '.join((x.text or '').strip() for x in el.findall('TechTypes/PrereqTech')) or '-'
        bon = txt(el, 'Bonus') or txt(el, 'PrereqBonus') or '-'
        orb = ' '.join((x.text or '').strip() for x in el.iter('BonusType') if x is not None) or '-'
        cats = ' '.join((x.text or '').strip() for x in el.findall('MapCategoryTypes/MapCategoryType')) or '-'
        a = txt(el, 'ArtDefineTag')
        pt = txt(el, 'PrereqTech')
        rows.append([ty, b, kind, pt or '-', techs, txt(el, 'ObsoleteTech') or '-', a or '-', art.get(a, 'NOART'),
                     txt(el, 'MovieDefineTag') or '-', txt(el, 'iCost') or '-', mg, mp, bon, orb, cats,
                     'plan' if pt in plan[b] else 'NOTPLAN'])

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'r17_buildings.tsv'), 'w', encoding='ascii') as f:
    f.write('type\tbatch\tkind\tprereq_tech\ttech_types\tobsolete_tech\tart\tbutton\tmovie\tcost\tmax_global\tmax_player\tbonus\tbonus_any\tmapcat\tplan\n')
    for r in rows:
        f.write('\t'.join(r) + '\n')
print('buildings', len(rows), Counter(r[2] for r in rows), 'by batch', dict(Counter(r[1] for r in rows)))
print('movie', sum(1 for r in rows if r[8] != '-'), 'no art', sum(1 for r in rows if r[7] == 'NOART'),
      'not on plan', [r[0] for r in rows if r[15] != 'plan'])
print('space (not only EARTH)', sum(1 for r in rows if r[14] != 'MAPCATEGORY_EARTH'), Counter(r[14] for r in rows if r[14] != 'MAPCATEGORY_EARTH'))
# plan rows met: count per (batch, tech) against need
got = Counter((r[1], r[3]) for r in rows)
short = [(b, t, got[(b, t)], plan[b][t]['need']) for b in plan for t in plan[b] if got[(b, t)] < int(plan[b][t]['need'] or 0)]
print('plan rows', sum(len(v) for v in plan.values()), 'short', short[:10])
print('obsolete', sum(1 for r in rows if r[5] != '-'), 'dup types', [k for k, v in Counter(r[0] for r in rows).items() if v > 1])
