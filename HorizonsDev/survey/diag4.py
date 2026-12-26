# -*- coding: utf-8 -*-
"""Spot checks on survey outputs (reads the TSVs just written)."""
import io, os, csv, sys
from collections import Counter, defaultdict

OUT = os.path.dirname(os.path.abspath(__file__))


def rd(name):
    with io.open(os.path.join(OUT, name), encoding='utf-8') as f:
        r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        hdr = next(r)
        return hdr, [dict(zip(hdr, row)) for row in r]


h, rows = rd('buildings_all.tsv')
print("buildings_all rows:", len(rows), "cols:", len(h))
bad = [r for r in rows if len(r) != len(h)]
print("rows with wrong column count:", len(bad))

print("\n--- stranded (live but needs dead building) ---")
st = [r for r in rows if r['StrandedBy(needs dead building)']]
print(len(st))
c = Counter((r['Class'], r['MapCategories'], os.path.basename(r['SourceFile'])) for r in st)
for k, n in c.most_common():
    print("%4d %s" % (n, k))
for r in st[:80]:
    print("   %-52s %-4s %-28s %-10s %s" % (r['Type'], r['Class'], r['PrereqTech'], r['MapCategories'][:10], r['StrandedBy(needs dead building)']))

print("\n--- live WW without PrereqTech ---")
for r in rows:
    if r['Class'] == 'WW' and not r['PrereqTech']:
        print("   %-48s %-10s cost=%-6s eff=%-28s %-10s sp=%s  src=%s" % (r['Type'], r['SubClass'], r['iCost'], r['EffTech'], r['EffEra'], r['SpecialBuildingType'], os.path.basename(r['SourceFile'])))
print("\n--- live NW without PrereqTech ---")
for r in rows:
    if r['Class'] == 'NW' and not r['PrereqTech']:
        print("   %-48s %-12s cost=%-6s eff=%-28s %-10s sp=%s  src=%s" % (r['Type'], r['SubClass'], r['iCost'], r['EffTech'], r['EffEra'], r['SpecialBuildingType'], os.path.basename(r['SourceFile'])))

print("\n--- WW subclass PUNK / CORP_HQ / CULTURE w/o special ---")
for r in rows:
    if r['Class'] == 'WW' and r['SubClass'] == 'PUNK':
        print("   PUNK %-44s %-28s %-10s cost=%s maps=%s" % (r['Type'], r['PrereqTech'], r['TechEra'], r['iCost'], r['MapCategories']))
for r in rows:
    if r['SubClass'] == 'CULTURE' and r['SpecialBuildingType'] != 'SPECIALBUILDING_C2C_CULTURE':
        print("   CULT-noSpecial %-44s %-4s %-28s cost=%s src=%s" % (r['Type'], r['Class'], r['PrereqTech'], r['iCost'], os.path.basename(r['SourceFile'])))
for r in rows:
    if r['SpecialBuildingType'] == 'SPECIALBUILDING_C2C_CULTURE' and not r['Type'].startswith('BUILDING_CULTURE_'):
        print("   Special-noPrefix %-44s %-4s %-28s cost=%s" % (r['Type'], r['Class'], r['PrereqTech'], r['iCost']))

print("\n--- WW not buildable (no iCost) ---")
for r in rows:
    if r['Class'] == 'WW' and r['Buildable'] == '0':
        print("   %-48s %-10s %-28s auto=%s src=%s" % (r['Type'], r['SubClass'], r['PrereqTech'], r['bAutoBuild'], os.path.basename(r['SourceFile'])))

print("\n--- NW not buildable (no iCost) ---")
for r in rows:
    if r['Class'] == 'NW' and r['Buildable'] == '0':
        print("   %-48s %-12s %-28s auto=%s src=%s" % (r['Type'], r['SubClass'], r['PrereqTech'], r['bAutoBuild'], os.path.basename(r['SourceFile'])))

print("\n--- Earth 'great' WW w/o MovieDefineTag ---")
for r in rows:
    if r['Class'] == 'WW' and r['EarthBuildable'] == '1' and r['Buildable'] == '1' and r['SubClass'] in ('', 'PUNK') and not r['MovieDefineTag']:
        print("   %-48s %-28s src=%s" % (r['Type'], r['PrereqTech'], os.path.basename(r['SourceFile'])))

print("\n--- EffTech differs from PrereqTech (count by reason) ---")
n = 0
cc = Counter()
for r in rows:
    if r['EffTech'] != r['PrereqTech']:
        n += 1
        cc[(r['Class'], 'noPrereq' if not r['PrereqTech'] else 'hasPrereq', r['SubClass'])] += 1
print(n)
for k, v in cc.most_common(30):
    print("%5d %s" % (v, k))

print("\n--- live buildings with ObsoleteTech disabled or equal... (info) ---")
print("with ObsoleteTech:", sum(1 for r in rows if r['ObsoleteTech']))

print("\n--- Earth+space mixed map categories among live buildable ---")
cc = Counter(r['MapCategories'] for r in rows if r['EarthBuildable'] == '1' and r['MapCategories'] not in ('EARTH',))
for k, v in cc.most_common():
    print("%5d %s" % (v, k))

h2, dead = rd('buildings_dead.tsv')
print("\n--- dead: by class / source ---")
cc = Counter((r['Class'], os.path.basename(r['SourceFile'])) for r in dead)
for k, v in sorted(cc.items()):
    print("%5d %s" % (v, k))
cc = Counter(r['MapCategories'] for r in dead)
print(cc.most_common(12))
