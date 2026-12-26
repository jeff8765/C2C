# -*- coding: utf-8 -*-
"""Final consistency checks on outputs + a few remaining model questions."""
import io, os, csv
from collections import Counter, defaultdict
import c2c_model as M

OUT = os.path.dirname(os.path.abspath(__file__))


def rd(name):
    with io.open(os.path.join(OUT, name), encoding='utf-8') as f:
        r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        hdr = next(r)
        rows = [row for row in r]
        bad = [row for row in rows if len(row) != len(hdr)]
        return hdr, [dict(zip(hdr, row)) for row in rows], len(bad)


for n in ('buildings_all.tsv', 'wonders.tsv', 'buildings_dead.tsv', 'tech_coverage.tsv', 'unloaded_module_buildings.tsv', 'wonder_tag_usage.tsv', 'national_wonder_tag_usage.tsv'):
    h, rows, bad = rd(n)
    print("%-34s rows=%5d cols=%2d malformed=%d" % (n, len(rows), len(h), bad))
for n in ('all_building_names.txt', 'all_building_types.txt', 'all_gametext_tags.txt', 'gaps.txt', 'cost_stats.txt', 'house_cost_rule.txt', 'summary.txt', 'answers_AD.txt'):
    with io.open(os.path.join(OUT, n), encoding='utf-8') as f:
        lines = f.read().split('\n')
    print("%-34s lines=%d" % (n, len(lines) - 1))

h, rows, _ = rd('buildings_all.tsv')
h2, dead, _ = rd('buildings_dead.tsv')
print("\nTECH_DUMMY as PrereqTech: live=%d dead=%d" % (sum(1 for r in rows if r['PrereqTech'] == 'TECH_DUMMY'), sum(1 for r in dead if r['PrereqTech'] == 'TECH_DUMMY')))
print("auto-build AND buildable (iCost>0):", sum(1 for r in rows if r['bAutoBuild'] == '1' and r['Buildable'] == '1'))
print("class x buildable x earth (live):")
c = Counter((r['Class'], r['Buildable'], r['EarthBuildable']) for r in rows)
for k in sorted(c):
    print("   ", k, c[k])

# wonders.tsv ordering check
hw, w, _ = rd('wonders.tsv')
print("\nwonders.tsv: first 5 / last 3")
for r in w[:5] + w[-3:]:
    print("   %-40s %-4s %-8s tech=%-30s era=%-12s x=%-4s eff=%s/%s cost=%s" % (r['Type'], r['Class'], r['SubClass'], r['PrereqTech'], r['TechEra'], r['TechGridX'], r['EffEra'], r['EffGridX'], r['iCost']))
print("wonders by class:", Counter(r['Class'] for r in w))

# model questions
m = M.build('listed')
B = m.buildings
print("\nEnabledCivilizationTypes users:")
c = Counter()
ex = defaultdict(list)
for t, e in B.items():
    el = e.el('EnabledCivilizationTypes')
    if el is None:
        continue
    civs = tuple(sorted(M.txt(x) for x in M.descend(el, 'CivilizationType')))
    k = 'WW' if e.get('iMaxGlobalInstances') == '1' else 'NW' if e.get('iMaxPlayerInstances') == '1' else 'REG'
    c[(civs, k, 'cost' if e.get('iCost') else 'nocost', os.path.basename(e.defined_in))] += 1
    ex[civs].append(t)
for k, n in c.most_common(20):
    print("%5d %s" % (n, k))
for civs, lst in list(ex.items())[:4]:
    print("   e.g.", civs, lst[:4])

print("\nPrereqGameOption users:", [(t, e.get('PrereqGameOption')) for t, e in B.items() if e.get('PrereqGameOption')])
print("VictoryPrereq users:", [(t, e.get('VictoryPrereq')) for t, e in B.items() if e.get('VictoryPrereq')])
print("iExtraPlayerInstances:", [(t, e.get('iExtraPlayerInstances')) for t, e in B.items() if e.get('iExtraPlayerInstances')])
print("bNoLimit=1 count by class:", Counter(('WW' if e.get('iMaxGlobalInstances') == '1' else 'NW' if e.get('iMaxPlayerInstances') == '1' else 'REG') for e in B.values() if e.get('bNoLimit') == '1'))

# name near-collisions: same name ignoring leading "The " / case / punctuation
import re
norm = defaultdict(list)
for t, e in B.items():
    nm = M.english(m, e.get('Description')) or ''
    k = re.sub(r'[^a-z0-9]+', ' ', nm.lower()).strip()
    k = re.sub(r'^the ', '', k)
    norm[k].append((t, nm))
near = [(k, v) for k, v in norm.items() if len(v) > 1]
print("\nnear-duplicate names (ignoring case/punctuation/leading 'The'):", len(near))
for k, v in near[:40]:
    print("   ", v)

# description key reuse
dk = defaultdict(list)
for t, e in B.items():
    dk[e.get('Description')].append(t)
print("Description keys shared by >1 Type:", sum(1 for k, v in dk.items() if len(v) > 1))

# unloaded
hu, un, _ = rd('unloaded_module_buildings.tsv')
print("\nunloaded module buildings by file:")
c = Counter((os.path.dirname(r['File(disabled module)']).replace('Assets\\Modules\\', ''), r['AlsoLoadedType']) for r in un)
for k in sorted(c):
    print("   ", k, c[k])
