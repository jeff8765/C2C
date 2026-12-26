# -*- coding: ascii -*-
"""Print the live shape (element paths with counts, one example each) of every structured civic tag."""
import collections, sys
import live_tv as L
from lxml import etree
live = L.Live()
paths = collections.Counter()
example = {}
for t, (e, f) in live.infos('civic').items():
    if 'Modules' in f:
        continue
    for ch in e:
        n = L.ln(ch)
        if n is None or not len(ch):
            continue
        for d in ch.iter():
            if d is ch or L.ln(d) is None:
                continue
            p = []
            x = d
            while x is not e:
                p.append(L.ln(x)); x = x.getparent()
            paths['/'.join(reversed(p))] += 1
        if n not in example or (len(etree.tostring(ch)) < len(example[n][1]) and len(ch) >= 1):
            example[n] = (t, etree.tostring(ch).decode())
want = sys.argv[1:]
for n in sorted(example):
    if want and n not in want:
        continue
    print('==', n, 'e.g.', example[n][0])
    print(example[n][1].replace(' xmlns="x-schema:../Schema/C2C_CIV4GameInfoSchema.xml"', '')[:900])
    for p, c in sorted(paths.items()):
        if p.split('/')[0] == n:
            print('   %-90s %d' % (p, c))
