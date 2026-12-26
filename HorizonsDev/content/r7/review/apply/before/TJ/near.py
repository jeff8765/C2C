# -*- coding: ascii -*-
"""Helper (research only): live ordinary buildings / wonders whose tech column lies near given columns.
    python near.py CLASS col [col ...]      CLASS = REG | NW | WW
"""
import csv, os, sys
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = list(csv.DictReader(open(os.path.join(HZ, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t'))
cls = sys.argv[1]
for c in [int(x) for x in sys.argv[2:]]:
    out = []
    for r in rows:
        if r['Class'] != cls or r['EarthBuildable'] != '1' or r['bAutoBuild'] == '1' or r['SpecialBuildingType']:
            continue
        if r['PrereqReligion'] or r['MapCategories'] != 'EARTH':
            continue
        try:
            x = int(r['EffGridX'] or r['TechGridX'])
        except ValueError:
            continue
        if abs(x - c) <= 2:
            out.append('%s|%s|x%d|%s' % (r['Type'], r['EnglishName'], x, r['iCost']))
    print('== col %d: %d' % (c, len(out)))
    print('  ' + '\n  '.join(out[:80]))
