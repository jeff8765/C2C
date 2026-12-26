# -*- coding: utf-8 -*-
# usage: python carriers.py ERA KEY [CLASS] -> the new buildings of that era (Earth) that carry a flattened effect key
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r7load import *
NEW, _ = load_staged()
era, key = sys.argv[1], sys.argv[2]
cls = sys.argv[3] if len(sys.argv) > 3 else 'REG'
tot = 0
for r in NEW:
    if TECH_ERA.get(r['tech']) == era and r['cls'] == cls and r['f'].get(key):
        tot += r['f'][key]
        print('  %-4s %-40s c%-3s %s=%s  %s' % (r['batch'], r['type'].replace('BUILDING_HZ_', ''), COSTCOL.get(r['tech']), key,
                                              r['f'][key], ','.join(r['mapcats'])[:20]))
print('  total', tot)
