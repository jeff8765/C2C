# -*- coding: utf-8 -*-
"""bfind.py PATTERN [PATTERN...] - live buildings whose Type or name matches, with tech x/era and class."""
import os, re, json, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
T = R['techs']
pats = [re.compile(p, re.I) for p in sys.argv[1:]]
rows = []
for b, v in R['buildings'].items():
    if not any(p.search(b) or p.search(v.get('name') or '') for p in pats):
        continue
    t = v.get('tech')
    x = T[t]['x'] if t in T else -1
    rows.append((x, b, v.get('name'), t, v.get('cls'), v.get('live'), ','.join(c.replace('MAPCATEGORY_', '') for c in v.get('cats') or [])))
for r in sorted(rows):
    print('x=%-3d %-48s %-34s %-34s %-4s live=%s %s' % r)
