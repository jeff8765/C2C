# -*- coding: utf-8 -*-
# usage: python tagscan.py TAGPREFIX [CLASS] -> every live buildable building whose effects contain the tag, with column
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r7load import load_live, COSTCOL, DISABLED
d = load_live()
tag = sys.argv[1]
cls = sys.argv[2] if len(sys.argv) > 2 else None
rows = []
for r in d['buildings']:
    if cls and r['cls'] != cls:
        continue
    if not r['cost'] or r['tech'] in DISABLED or r['tech'] not in COSTCOL:
        continue
    for p in r['eff'].split('; '):
        if p.startswith(tag + '='):
            rows.append((COSTCOL[r['tech']], r['cls'], r['type'], p[:150], ','.join(r['mapcats'])[:30]))
for x in sorted(rows):
    print('c%-4s %-3s %-50s %s [%s]' % x)
print(len(rows))
