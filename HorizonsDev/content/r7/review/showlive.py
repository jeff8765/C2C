# -*- coding: utf-8 -*-
# usage: python showlive.py PATTERN ... -> live buildings (from the cache) whose Type or name contains a pattern
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r7load import load_live, COSTCOL, TECH_ERA
d = load_live()
pats = [a.upper() for a in sys.argv[1:]]
for r in d['buildings']:
    if any(p == r['type'] or (p.startswith('=') and p[1:] == r['type']) for p in pats) or \
       any(not p.startswith('=') and (p in r['type'] or p in r['name'].upper()) for p in pats):
        print('## %s | %s | %s | %s col %s %s | cost %s | obs %s' % (r['type'], r['name'], r['cls'], r['tech'],
              COSTCOL.get(r['tech']), TECH_ERA.get(r['tech']), r['cost'], r['obsolete']))
        print('   EFF: ' + r['eff'][:1500])
        print('   REQ: ' + r['req'][:600])
