# -*- coding: utf-8 -*-
"""Diagnostics 2: what is inside the WW / NW classes; tech gates."""
import os, re
from collections import Counter, defaultdict
import c2c_model as M

m = M.build('listed')
B = m.buildings
T = m.techs


def cls(e):
    if e.get('iMaxGlobalInstances') == '1':
        return 'WW'
    if e.get('iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


def prefix(t):
    p = t.split('_')
    return '_'.join(p[:2]) if len(p) > 2 else t


print("both iMaxGlobal and iMaxPlayer:", [t for t, e in B.items() if e.get('iMaxGlobalInstances') == '1' and e.get('iMaxPlayerInstances') == '1'][:20])

for c in ('WW', 'NW', 'REG'):
    S = [(t, e) for t, e in B.items() if cls(e) == c]
    print("\n===== %s: %d =====" % (c, len(S)))
    cc = Counter((os.path.basename(e.defined_in), 'cost>0' if e.get('iCost') else 'nocost') for t, e in S)
    for k, n in sorted(cc.items()):
        print("%6d  %-48s %s" % (n, k[0], k[1]))
    cc = Counter((e.get('SpecialBuildingType', '-'), 'cost>0' if e.get('iCost') else 'nocost') for t, e in S)
    print("  -- by SpecialBuildingType")
    for k, n in sorted(cc.items(), key=lambda x: -x[1])[:60]:
        print("%6d  %-48s %s" % (n, k[0], k[1]))
    if c != 'REG':
        cc = Counter((prefix(t), 'cost>0' if e.get('iCost') else 'nocost') for t, e in S)
        print("  -- by Type prefix (top)")
        for k, n in sorted(cc.items(), key=lambda x: -x[1])[:40]:
            print("%6d  %-48s %s" % (n, k[0], k[1]))

print("\n===== type prefix overall (first 2 tokens), top 60 =====")
cc = Counter(prefix(t) for t in B)
for k, n in cc.most_common(60):
    print("%6d  %s" % (n, k))

print("\n===== buildings without iCost: breakdown =====")
S = [(t, e) for t, e in B.items() if not e.get('iCost')]
cc = Counter((os.path.basename(e.defined_in), cls(e), 'auto' if e.get('bAutoBuild') == '1' else '-', 'hasTech' if e.get('PrereqTech') else 'noTech') for t, e in S)
for k, n in sorted(cc.items(), key=lambda x: -x[1]):
    print("%6d  %s" % (n, k))

print("\n===== PrereqTech refs: unknown / disabled =====")
unk = Counter()
dis = Counter()
for t, e in B.items():
    pt = e.get('PrereqTech')
    if not pt or pt == 'NONE':
        continue
    if pt not in T:
        unk[pt] += 1
    elif T[pt].get('bDisable') == '1':
        dis[pt] += 1
print("unknown techs:", dict(unk))
print("buildings on disabled PrereqTech:", sum(dis.values()), "distinct techs:", len(dis))
for k, n in dis.most_common(200):
    print("%5d  %s (%s)" % (n, k, T[k].get('Era')))

print("\n===== TechTypes referencing disabled techs (while PrereqTech is fine) =====")
n = 0
for t, e in B.items():
    tt = [x for x in e.list('TechTypes') if x]
    bad = [x for x in tt if x not in T or T[x].get('bDisable') == '1']
    pt = e.get('PrereqTech')
    pt_ok = (not pt) or (pt in T and T[pt].get('bDisable') != '1')
    if bad and pt_ok:
        n += 1
        print("   ", t, "PrereqTech=", pt, "bad TechTypes=", bad)
print("count:", n)

print("\n===== SpecialBuilding gates =====")
for st, se in m.special.items():
    tp = se.get('TechPrereq')
    n = sum(1 for e in B.values() if e.get('SpecialBuildingType') == st)
    flag = ''
    if tp and (tp not in T or T[tp].get('bDisable') == '1'):
        flag = 'DISABLED TECH'
    print("%5d  %-52s TechPrereq=%-32s bValid=%s maxPlayer=%s %s" % (n, st, tp, se.get('bValid'), se.get('iMaxPlayerInstances'), flag))
unk = Counter(e.get('SpecialBuildingType') for e in B.values() if e.get('SpecialBuildingType') and e.get('SpecialBuildingType') not in m.special)
print("unknown special building types:", dict(unk))

print("\n===== Religion gates =====")
for rt, re_ in m.religions.items():
    tp = re_.get('TechPrereq')
    n = sum(1 for e in B.values() if rt in (e.get('PrereqReligion'), e.get('ReligionType'), e.get('StateReligion'), e.get('HolyCity')))
    flag = ''
    if tp and (tp not in T or T[tp].get('bDisable') == '1'):
        flag = 'DISABLED TECH'
    print("%5d  %-36s TechPrereq=%-32s %s" % (n, rt, tp, flag))

print("\n===== eras: english names =====")
for e in m.eras:
    print("  ", e, "->", M.english(m, m.era_desc_key[e]))

print("\n===== buildings w/o english name =====")
miss = [(t, e.get('Description')) for t, e in B.items() if M.english(m, e.get('Description')) in (None, '')]
print(len(miss))
for x in miss[:40]:
    print("   ", x)

print("\n===== RELIC_EDINBURGH_CASTLE MapCategoryTypes dup =====")
e = B['BUILDING_RELIC_EDINBURGH_CASTLE']
root = M.parse_xml(e.defined_in)
for info in M.descend(root, 'BuildingInfo'):
    if M.kidtxt(info, 'Type') == 'BUILDING_RELIC_EDINBURGH_CASTLE':
        for c in M.kids(info, 'MapCategoryTypes'):
            print("   ", [M.txt(x) for x in M.kids(c)])
