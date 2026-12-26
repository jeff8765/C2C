"""Minimum prerequisite closure (AND all, cheapest OR) of TECH_TRIBALISM and TECH_SEDENTARY_LIFESTYLE, costs from save_techs_r13.tsv.
Module entries that restate prereqs replace the core ones (prints where they differ).  Read only."""
import csv
import glob
import os
import re
import xml.etree.ElementTree as ET
A = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
R = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r13\research"
cost, col, hz = {}, {}, {}
for r in csv.DictReader(open(os.path.join(R, 'save_techs_r13.tsv'), encoding='utf-8-sig'), delimiter='\t'):
    cost[r['type']] = int(r['research_cost_est'] or 0)
    col[r['type']] = int(r['col'])
    hz[r['type']] = r['hz'] == '1'
pre = {}
files = sorted(glob.glob(os.path.join(A, 'XML', '**', '*TechInfos*.xml'), recursive=True)) + \
    sorted(glob.glob(os.path.join(A, 'Modules', '**', '*TechInfos*.xml'), recursive=True))
for f in files:
    if 'zWIP' in f or 'Multimaps' in f:
        continue
    root = ET.fromstring(re.sub(r'\sxmlns(:\w+)?="[^"]*"', '', open(f, encoding='utf-8', errors='replace').read(), count=5))
    for t in root.iter('TechInfo'):
        ty = t.findtext('Type')
        a = [x.text for x in t.findall('AndPreReqs/PrereqTech')] + [x.text for x in t.findall('AndPreReqs/TechType')]
        o = [x.text for x in t.findall('OrPreReqs/PrereqTech')] + [x.text for x in t.findall('OrPreReqs/TechType')]
        if ty in pre and (a or o) and (a, o) != pre[ty]:
            print('override', ty, os.path.basename(f), pre[ty], '->', (a, o))
        if ty not in pre or a or o:
            pre[ty] = (a, o)


def closure(t, seen):
    if t in seen or t not in pre:
        return
    seen.add(t)
    a, o = pre[t]
    for x in a:
        closure(x, seen)
    if o:
        best = min(o, key=lambda x: cost.get(x, 0) + sum(cost.get(y, 0) for y in _c(x)))
        closure(best, seen)


def _c(x):
    s = set()
    closure(x, s)
    return s


for goal in ('TECH_TRIBALISM', 'TECH_SEDENTARY_LIFESTYLE'):
    s = set()
    closure(goal, s)
    print(goal, 'techs', len(s), 'cost', sum(cost.get(x, 0) for x in s), 'pack techs on path', sorted(x for x in s if hz.get(x)),
          'pack cost', sum(cost.get(x, 0) for x in s if hz.get(x)))
