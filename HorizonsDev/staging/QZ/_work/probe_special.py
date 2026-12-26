# -*- coding: utf-8 -*-
"""probe_special.py - group the no-iCost buildings by Type prefix, and list who grants them (events, units, FreeBuilding, Python)."""
import os, re, csv, sys, collections, glob
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
f = os.path.join(HZ, 'survey', 'buildings_all.tsv')
rows = list(csv.DictReader(open(f, encoding='utf-8', errors='replace'), delimiter='\t'))
neg = [r for r in rows if r['Buildable'] != '1']
pref = collections.Counter()
for r in neg:
    t = r['Type'][len('BUILDING_'):]
    p = t.split('_')[0]
    pref[(p, r['SourceFile'].split('\\')[-1])] += 1
for (p, sf), n in sorted(pref.items(), key=lambda x: -x[1]):
    print('%4d %-28s %s' % (n, p, sf))
# singles in SpecialBuildings not in big families
fam = set(p for (p, sf), n in pref.items() if n >= 4)
print('\n-- small families / singles --')
for r in neg:
    t = r['Type'][len('BUILDING_'):]
    if t.split('_')[0] not in fam:
        print(r['Type'], '|', r['EnglishName'], '|', r['Class'], '|', r['PrereqTech'], '|', r['ObsoleteTech'], '|', r['SourceFile'].split('\\')[-1])
