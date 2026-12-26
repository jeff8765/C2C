# -*- coding: utf-8 -*-
"""Read-only: python tags_uc.py UNIT_A,UNIT_B tag1,tag2   -> prints those tags (lists flattened) of merged live units."""
import sys
from livexml_uc import load, child, ln

U, A, O = load()
units = sys.argv[1].split(',')
tags = sys.argv[2].split(',') if len(sys.argv) > 2 else None
for t in units:
    e = U.get(t)
    if e is None:
        e = A.get(t)
    if e is None:
        print(t, 'MISSING')
        continue
    print('==', t)
    for c in e:
        n = ln(c)
        if not n or (tags and n not in tags):
            continue
        kids = [x for x in c.iter() if ln(x) and x is not c and not [y for y in x if ln(y)]]
        v = ' '.join((x.text or '').strip() for x in kids) if kids else (c.text or '').strip()
        print('   %-28s %s' % (n, v[:300]))
