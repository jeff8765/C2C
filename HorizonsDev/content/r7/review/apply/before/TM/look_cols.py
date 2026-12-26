# -*- coding: utf-8 -*-
"""Survey helper for batch TM: live buildable Earth buildings of a class between two tech columns.
    python look_cols.py WW 25 30
"""
import csv, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
rows = list(csv.DictReader(io.open(os.path.join(HZ, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t'))
cls, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for r in rows:
    try:
        x = int(r['TechGridX'] or r['EffGridX'] or -1)
    except ValueError:
        continue
    if r['Buildable'] == '1' and r['Class'] == cls and lo <= x <= hi and 'EARTH' in r['MapCategories'] and not r['SubClass']:
        print(r['Type'], x, r['iCost'])
