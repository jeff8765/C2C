# -*- coding: utf-8 -*-
# usage: python keyscan.py FLATKEY [CLASS] [MINCOL] [MAXCOL] -> live buildable buildings with that flattened effect key, by value
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r7load import load_live, COSTCOL, DISABLED
d = load_live()
key = sys.argv[1]
cls = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else None
lo = int(sys.argv[3]) if len(sys.argv) > 3 else 0
hi = int(sys.argv[4]) if len(sys.argv) > 4 else 999
rows = []
for r in d['buildings']:
    if cls and r['cls'] != cls:
        continue
    if not r['cost'] or r['tech'] in DISABLED or r['tech'] not in COSTCOL or r['auto'] or r['special']:
        continue
    c = COSTCOL[r['tech']]
    if not lo <= c <= hi:
        continue
    v = r['f'].get(key)
    if v:
        rows.append((v, c, r['cls'], r['type'], ','.join(r['mapcats'])[:20]))
rows.sort(key=lambda x: -abs(x[0]))
for x in rows[:25]:
    print('%8s c%-4s %-3s %-50s [%s]' % x)
print('n =', len(rows))
