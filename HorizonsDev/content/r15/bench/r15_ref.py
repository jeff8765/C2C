"""Round 15 bench (r14-bench, 2026-12-06): reference tables for the in-game census (U2), read from final\\ and the plan.

    python -I r15_ref.py      -> bench\\ref\\r15_items.tsv (kind, type, button, prereq tech, movie define, file)
                                  bench\\ref\\r15_techs.tsv (type, x, y, or, and, round) = the 9 + every tech that needs one
"""
import glob
import os
import xml.etree.ElementTree as ET

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
R15 = os.path.join(HZ, 'content', 'r15')
OUT = os.path.join(R15, 'bench', 'ref')
os.makedirs(OUT, exist_ok=True)
NS = '{x-schema:C2C_Sol_Schema.xml}'


def strip(t):
    return t.split('}', 1)[1] if '}' in t else t


rows = ['kind\ttype\tbutton\tprereq\tmovie\tfile']
for f in sorted(glob.glob(os.path.join(HZ, 'final', 'Assets', 'Modules', 'Horizons', 'Horizons_L?_*.xml'))):
    base = os.path.basename(f)
    if 'ArtDefines' in base or base[9:11] not in ('LV', 'LH', 'LW', 'LK', 'LS', 'LP', 'LO', 'LT'):
        continue                       # Horizons_LA.. are round 14's thread batches, not round 15
    root = ET.parse(f).getroot()
    for el in root.iter():
        tag = strip(el.tag)
        kind = {'BuildingInfo': 'building', 'ProjectInfo': 'project', 'EventTriggerInfo': 'trigger', 'EventInfo': 'event'}.get(tag)
        if not kind:
            continue
        vals = {}
        for ch in el:
            vals[strip(ch.tag)] = (ch.text or '').strip()
        rows.append('\t'.join([kind, vals.get('Type', '?'), vals.get('Button', '-') or '-', vals.get('PrereqTech', '-') or '-',
                               vals.get('MovieDefineTag', '-') or '-', base]))
open(os.path.join(OUT, 'r15_items.tsv'), 'w', encoding='utf-8').write('\n'.join(rows) + '\n')

plan = [l.rstrip('\n').split('\t') for l in open(os.path.join(R15, 'TECH_PLAN_R15.tsv'), encoding='utf-8')]
h = plan[0]
P = [dict(zip(h, r)) for r in plan[1:]]
new = set(r['type'] for r in P if r['round'] == '15')
out = ['type\tx\ty\tor\tand\tround']
for r in P:
    deps = set((r['or'] + ' ' + r['and']).split())
    if r['type'] in new or deps & new:
        out.append('\t'.join([r['type'], r['x_new'], r['y'], r['or'], r['and'], r['round']]))
open(os.path.join(OUT, 'r15_techs.tsv'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
import collections
print('items', collections.Counter(r.split('\t')[0] for r in rows[1:]), 'techs', len(out) - 1, 'new', len(new))
