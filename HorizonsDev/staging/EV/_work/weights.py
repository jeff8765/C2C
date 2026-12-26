# -*- coding: utf-8 -*-
"""weights.py - estimate the pool of core triggers still eligible in the late game and their weights."""
import os, re, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
techs = R['techs']
trig = [l.rstrip('\n') for l in open(os.path.join(HERE, 'core_triggers.txt'), encoding='utf-8')]


def field(l, name):
    m = re.search(r'(?:^| \| )%s=([^|]*?)(?: \||$)' % name, l)
    return m.group(1).strip() if m else None


rows = []
for l in trig:
    typ = field(l, 'Type')
    w = field(l, 'iWeight')
    if w is None:
        continue
    w = int(w)
    rec = field(l, 'bRecurring') == '1'
    obs = re.findall(r'ObsoleteTech=(TECH_\w+)', l)
    obsx = min([techs[t]['x'] for t in obs if t in techs] or [999])
    obs_enabled = [t for t in obs if t in techs and techs[t]['enabled']]
    obsx_en = min([techs[t]['x'] for t in obs_enabled] or [999])
    pre = re.findall(r'PrereqTech=(TECH_\w+)', l)
    prex = max([techs[t]['x'] for t in pre if t in techs] or [0])
    mult = 'B' if field(l, 'bProbabilityBuildingMultiply') == '1' else ('U' if field(l, 'bProbabilityUnitMultiply') == '1' else '')
    py = 'Py' if 'PythonCanDo' in l else ''
    rows.append((typ, w, rec, obsx_en, prex, mult, py, field(l, 'bPickCity') == '1'))

print('triggers with weight:', len(rows))
late = [r for r in rows if r[2] and r[3] >= 100 and r[1] > 0]
print('recurring, not obsolete by x100 (Nanotech), weight>0:', len(late))
print('  sum of base weights:', sum(r[1] for r in late))
print('  with building multiply:', sum(1 for r in late if r[5] == 'B'), ' unit multiply:', sum(1 for r in late if r[5] == 'U'))
print('  weight histogram:', sorted(collections.Counter(r[1] for r in late).items()))
print('  with python gates:', sum(1 for r in late if r[6]))
for r in sorted(late, key=lambda r: -r[1])[:60]:
    print('   %-45s w=%-5d %s %s prex=%d obsx=%d' % (r[0].replace('EVENTTRIGGER_', ''), r[1], r[5], r[6], r[4], r[3]))
allw = collections.Counter(r[1] for r in rows)
print('all weights histogram:', sorted(allw.items()))
