# -*- coding: utf-8 -*-
"""techs.py - print the tech table (Type, name, era, x, y) for chosen eras, or matching keywords.
python techs.py ERA[,ERA...]     e.g. PREHISTORIC,ANCIENT
python techs.py -k word1,word2   keyword search in Type / English name
"""
import os, csv, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
rows = list(csv.DictReader(open(os.path.join(HZ, 'survey', 'tech_coverage.tsv'), encoding='utf-8', errors='replace'), delimiter='\t'))
if sys.argv[1] == '-k':
    keys = [k.lower() for k in sys.argv[2].split(',')]
    for r in rows:
        s = (r['Type'] + ' ' + r['EnglishName']).lower()
        if any(k in s for k in keys):
            print('%-40s %-34s %-12s x%-4s y%-4s cost %s' % (r['Type'], r['EnglishName'], r['Era'], r['iGridX'], r['iGridY'], r['iCost']))
else:
    eras = sys.argv[1].upper().split(',')
    sel = [r for r in rows if r['Era'] in eras]
    sel.sort(key=lambda r: (int(r['iGridX']), int(r['iGridY'])))
    for r in sel:
        print('%-40s %-34s %-12s x%-4s y%-4s' % (r['Type'], r['EnglishName'], r['Era'], r['iGridX'], r['iGridY']))
